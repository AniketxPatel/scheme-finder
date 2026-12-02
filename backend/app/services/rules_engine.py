from __future__ import annotations

from typing import Any, Literal, NamedTuple

from pydantic import BaseModel

from app.schemas.profile import UserProfile
from app.schemas.result import EligibilityStatus, MatchResponse, SchemeMatchResult
from app.schemas.scheme import RuleNode, Scheme

_OPS = {
    "eq": lambda a, b: a == b,
    "neq": lambda a, b: a != b,
    "gt": lambda a, b: a > b,
    "gte": lambda a, b: a >= b,
    "lt": lambda a, b: a < b,
    "lte": lambda a, b: a <= b,
    "in": lambda a, b: a in b,
    "not_in": lambda a, b: a not in b,
    "contains": lambda a, b: b in a,
}

_SINGLE_OP_MAP = {
    "==": "eq",
    ">": "gt",
    ">=": "gte",
    "<": "lt",
    "<=": "lte",
}


class SingleRule(BaseModel):
    field: str
    op: Literal["==", ">", ">=", "<", "<="]
    value: Any
    reason: str | None = None


class SingleRuleResult(NamedTuple):
    passed: bool
    reason: str


def evaluate_single_rule(profile: UserProfile, rule: SingleRule) -> SingleRuleResult:
    """Evaluate one rule deterministically against a Use`rProfile (no scheme logic)."""
    actual = _get_field(profile, rule.field)
    if actual is None:
        return SingleRuleResult(False, f"Missing profile field: {rule.field}")

    label = rule.reason or f"{rule.field} {rule.op} {rule.value}"
    op_fn = _OPS[_SINGLE_OP_MAP[rule.op]]
    try:
        passed = op_fn(_norm(actual), _norm(rule.value))
    except TypeError:
        return SingleRuleResult(False, f"Cannot compare {rule.field} with {rule.op} {rule.value}")

    if passed:
        return SingleRuleResult(True, f"Passed: {label}")
    return SingleRuleResult(False, f"Failed: {label} (got {actual})")


def _norm(val: Any) -> Any:
    if isinstance(val, str):
        return val.strip().lower()
    if isinstance(val, list):
        return [_norm(v) for v in val]
    return val


def _get_field(profile: UserProfile, field: str) -> Any:
    if hasattr(profile, field) and field != "extra":
        return getattr(profile, field)
    return profile.extra.get(field)


def evaluate_node(
    node: RuleNode, profile: UserProfile
) -> tuple[EligibilityStatus, list[str], list[str], list[str]]:
    """Return (status, matched_reasons, failed_reasons, missing_fields)."""
    if node.all is not None:
        results = [evaluate_node(c, profile) for c in node.all]
        matched = [r for _, m, _, _ in results for r in m]
        failed = [r for _, _, f, _ in results for r in f]
        missing = list(dict.fromkeys(k for _, _, _, ms in results for k in ms))
        if any(s == "not_eligible" for s, _, _, _ in results):
            return "not_eligible", matched, failed, missing
        if any(s == "maybe" for s, _, _, _ in results):
            return "maybe", matched, failed, missing
        return "eligible", matched, failed, missing

    if node.any is not None:
        results = [evaluate_node(c, profile) for c in node.any]
        matched = [r for s, m, _, _ in results if s == "eligible" for r in m]
        failed = [r for _, _, f, _ in results for r in f]
        missing = list(dict.fromkeys(k for _, _, _, ms in results for k in ms))
        if any(s == "eligible" for s, _, _, _ in results):
            return "eligible", matched, [], []
        if any(s == "maybe" for s, _, _, _ in results):
            return "maybe", matched, failed, missing
        return "not_eligible", [], failed, []

    if node.not_ is not None:
        status, matched, failed, missing = evaluate_node(node.not_, profile)
        if status == "eligible":
            return "not_eligible", [], [node.reason or "Excluded by negation rule"], []
        if status == "not_eligible":
            return "eligible", [node.reason or "Exclusion condition not met"], [], []
        return "maybe", matched, failed, missing

    assert node.field is not None and node.op is not None
    actual = _get_field(profile, node.field)
    if actual is None:
        return "maybe", [], [], [node.field]

    label = node.reason or f"{node.field} {node.op} {node.value}"
    try:
        passed = _OPS[node.op](_norm(actual), _norm(node.value))
    except TypeError:
        return "not_eligible", [], [f"Invalid comparison for {label}"], []

    if passed:
        return "eligible", [label], [], []
    return "not_eligible", [], [label], []


def evaluate_scheme(scheme: Scheme, profile: UserProfile) -> SchemeMatchResult:
    status, matched, failed, missing = evaluate_node(scheme.eligibility_rules, profile)
    return SchemeMatchResult(
        scheme_id=scheme.id,
        scheme_name=scheme.name,
        level=scheme.level,
        state=scheme.state,
        status=status,
        matched_reasons=matched,
        failed_reasons=failed,
        missing_fields=missing,
        benefit=scheme.benefit,
        source=scheme.source,
        trust=scheme.trust,
    )


def match_schemes(schemes: list[Scheme], profile: UserProfile) -> MatchResponse:
    grouped: dict[EligibilityStatus, list[SchemeMatchResult]] = {
        "eligible": [],
        "maybe": [],
        "not_eligible": [],
    }
    for scheme in schemes:
        if scheme.source.status != "active":
            continue
        res = evaluate_scheme(scheme, profile)
        grouped[res.status].append(res)
    return MatchResponse(**grouped)
