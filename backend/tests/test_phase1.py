import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import load_rag_chunks, load_schemes
from app.main import app
from app.schemas.profile import UserProfile
from app.schemas.scheme import (
    BenefitInfo,
    ReviewTrust,
    RuleNode,
    Scheme,
    SchemeDetail,
    SourceInfo,
)
from app.services.rules_engine import (
    SingleRule,
    evaluate_node,
    evaluate_single_rule,
    match_schemes,
)

client = TestClient(app)


def _profile(**overrides: object) -> UserProfile:
    base: dict[str, object] = {
        "state": "Gujarat",
        "age": 30,
        "gender": "male",
        "annual_income": 100000,
        "occupation": "farmer",
        "category": "general",
        "family_size": 4,
        "is_student": False,
        "is_farmer": True,
        "has_disability": False,
    }
    base.update(overrides)
    return UserProfile.model_validate(base)


def test_seed_dataset_validates_and_links() -> None:
    schemes = load_schemes()
    chunks = load_rag_chunks()
    assert len(schemes) >= 8
    scheme_ids = {s.id for s in schemes}
    assert all(c.scheme_id in scheme_ids for c in chunks)


def test_user_profile_validation_and_privacy() -> None:
    p = _profile(state="  Maharashtra ", gender="FEMALE", district="  ", marital_status="Married")
    assert p.state == "maharashtra"
    assert p.gender == "female"
    assert p.district is None
    assert p.marital_status == "married"

    with pytest.raises(ValidationError):
        _profile(aadhaar="1234-5678-9012")  # Rejects unrequested PII

    with pytest.raises(ValidationError):
        _profile(age=150)

    with pytest.raises(ValidationError):
        _profile(annual_income=-1)


def test_rules_engine_tri_state_and_negation() -> None:
    rule = RuleNode.model_validate(
        {
            "all": [
                {"field": "age", "op": "gte", "value": 18, "reason": "Adult"},
                {"not": {"field": "is_student", "op": "eq", "value": True}, "reason": "Not a student"},
            ]
        }
    )
    assert evaluate_node(rule, _profile(age=25, is_student=False))[0] == "eligible"
    assert evaluate_node(rule, _profile(age=25, is_student=True))[0] == "not_eligible"

    opt_rule = RuleNode(field="marital_status", op="eq", value="widowed")
    status, _, _, missing = evaluate_node(opt_rule, _profile())
    assert status == "maybe"
    assert missing == ["marital_status"]


def test_match_farmer_profile() -> None:
    res = match_schemes(
        load_schemes(),
        _profile(age=45, annual_income=90000, is_farmer=True, is_student=False, gender="male"),
    )
    eligible_ids = {s.scheme_id for s in res.eligible}
    not_eligible_ids = {s.scheme_id for s in res.not_eligible}
    assert {"pm-kisan", "ayushman-bharat-pmjay", "pmay-gramin"} <= eligible_ids
    assert "sukanya-samriddhi" in not_eligible_ids


def test_api_endpoints() -> None:
    assert client.get("/health").status_code == 200
    assert len(client.get("/api/v1/schemes").json()) >= 8

    detail_resp = client.get("/api/v1/schemes/pm-kisan")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["name"] == "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)"
    assert detail["level"] == "central"
    assert detail["jurisdiction"] == "All India"
    assert detail["official_source_url"] == "https://pmkisan.gov.in/"
    assert detail["last_verified_at"] == "2026-12-01"
    assert detail["review_status"] == "verified_by_reviewer"
    assert detail["missing_fields"] == []

    assert client.get("/api/v1/schemes/does-not-exist").status_code == 404
    assert len(client.get("/api/v1/schemes/pm-kisan/chunks").json()) >= 1

    resp = client.post(
        "/api/v1/eligibility/check",
        json=_profile(age=65, annual_income=80000, gender="female").model_dump(),
    )
    assert resp.status_code == 200
    eligible_ids = {s["scheme_id"] for s in resp.json()["eligible"]}
    assert "ignoaps" in eligible_ids
    assert "ayushman-bharat-pmjay" in eligible_ids


def test_scheme_detail_surfaces_missing_fields() -> None:
    sparse = Scheme(
        id="sparse-state",
        name="Sparse State Scheme",
        level="state",
        category="welfare",
        source=SourceInfo(url="https://example.gov.in/", last_verified_at="2026-12-01"),
        eligibility_rules=RuleNode(field="age", op="gte", value=18),
        benefit=BenefitInfo(),
        trust=ReviewTrust(trust_label="auto_extracted_unreviewed"),
    )
    detail = SchemeDetail.from_scheme(sparse)
    assert detail.missing_fields == [
        "jurisdiction",
        "short_description",
        "benefit_summary",
        "eligibility_summary",
        "documents_required",
        "how_to_apply",
    ]


def test_evaluate_single_rule_all_five_operators() -> None:
    p = _profile(age=60, annual_income=90000, state="Gujarat", family_size=4)
    assert evaluate_single_rule(p, SingleRule(field="state", op="==", value="gujarat")).passed is True
    assert evaluate_single_rule(p, SingleRule(field="age", op=">", value=59)).passed is True
    assert evaluate_single_rule(p, SingleRule(field="age", op=">=", value=60)).passed is True
    assert evaluate_single_rule(p, SingleRule(field="annual_income", op="<", value=100000)).passed is True
    assert evaluate_single_rule(p, SingleRule(field="family_size", op="<=", value=4)).passed is True

    failed = evaluate_single_rule(p, SingleRule(field="age", op=">=", value=65))
    assert failed.passed is False
    assert "got 60" in failed.reason

    missing = evaluate_single_rule(p, SingleRule(field="district", op="==", value="surat"))
    assert missing.passed is False
    assert "Missing profile field: district" in missing.reason

    with pytest.raises(ValidationError):
        SingleRule(field="age", op="!=", value=60)  # Unsupported operator rejected
