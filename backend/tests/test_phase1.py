from fastapi.testclient import TestClient

from app.core.config import load_rag_chunks, load_schemes
from app.main import app
from app.schemas.profile import UserProfile
from app.schemas.scheme import RuleNode
from app.services.rules_engine import evaluate_node, match_schemes

client = TestClient(app)


def test_seed_dataset_validates_and_links() -> None:
    schemes = load_schemes()
    chunks = load_rag_chunks()
    assert len(schemes) >= 8
    scheme_ids = {s.id for s in schemes}
    assert all(c.scheme_id in scheme_ids for c in chunks)


def test_rules_engine_tri_state_and_negation() -> None:
    rule = RuleNode.model_validate(
        {
            "all": [
                {"field": "age", "op": "gte", "value": 18, "reason": "Adult"},
                {"not": {"field": "is_student", "op": "eq", "value": True}, "reason": "Not a student"},
            ]
        }
    )
    assert evaluate_node(rule, UserProfile(age=25, is_student=False))[0] == "eligible"
    assert evaluate_node(rule, UserProfile(age=25, is_student=True))[0] == "not_eligible"
    status, _, _, missing = evaluate_node(rule, UserProfile(age=25))
    assert status == "maybe"
    assert missing == ["is_student"]


def test_match_farmer_profile() -> None:
    res = match_schemes(
        load_schemes(),
        UserProfile(age=45, annual_income=90000, is_farmer=True, is_student=False, gender="male"),
    )
    eligible_ids = {s.scheme_id for s in res.eligible}
    not_eligible_ids = {s.scheme_id for s in res.not_eligible}
    assert {"pm-kisan", "ayushman-bharat-pmjay", "pmay-gramin"} <= eligible_ids
    assert "sukanya-samriddhi" in not_eligible_ids


def test_api_endpoints() -> None:
    assert client.get("/health").status_code == 200
    assert len(client.get("/api/v1/schemes").json()) >= 8
    assert client.get("/api/v1/schemes/pm-kisan").status_code == 200
    assert client.get("/api/v1/schemes/does-not-exist").status_code == 404
    assert len(client.get("/api/v1/schemes/pm-kisan/chunks").json()) >= 1

    resp = client.post(
        "/api/v1/eligibility/check",
        json={"age": 65, "annual_income": 80000, "gender": "female"},
    )
    assert resp.status_code == 200
    eligible_ids = {s["scheme_id"] for s in resp.json()["eligible"]}
    assert "ignoaps" in eligible_ids
    assert "ayushman-bharat-pmjay" in eligible_ids
