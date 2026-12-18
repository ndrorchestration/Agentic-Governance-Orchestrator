"""Fail-closed policy semantics: vacuous policies are not eligible, and gate source can be pinned."""

from governed_repo import (
    ChangeIdentity,
    GateReceipt,
    GateRequirement,
    PromotionPolicy,
    PromotionReason,
    assess_promotion,
)


def _identity() -> ChangeIdentity:
    return ChangeIdentity("o/r", "pr-1", "base", "head", "base", "head", "2026-12-17T00:00:00Z")


def _receipt(source_identity=None) -> GateReceipt:
    return GateReceipt("ci", "completed", "success", "2026-12-17T00:00:00Z", source_identity, "head", "base")


def test_empty_policy_is_not_eligible() -> None:
    receipt = assess_promotion(_identity(), PromotionPolicy(), [])
    assert receipt.eligible is False
    assert receipt.reason_code is PromotionReason.POLICY_EMPTY


def test_policy_with_only_optional_gates_is_not_eligible() -> None:
    policy = PromotionPolicy(required_gates=(GateRequirement("ci", "quality", required=False),))
    receipt = assess_promotion(_identity(), policy, [])
    assert receipt.eligible is False
    assert receipt.reason_code is PromotionReason.POLICY_EMPTY


def test_expected_source_identity_mismatch_fails_the_gate() -> None:
    policy = PromotionPolicy(
        required_gates=(GateRequirement("ci", "quality", expected_source_identity="github-app:github-actions:15368"),)
    )
    receipt = assess_promotion(_identity(), policy, [_receipt("github-app:evil-app:999")])
    assert receipt.eligible is False
    assert receipt.reason_code is PromotionReason.REQUIRED_CHECK_FAILED
    assert receipt.failed_gate_ids == ("ci",)


def test_missing_source_identity_fails_when_one_is_expected() -> None:
    policy = PromotionPolicy(
        required_gates=(GateRequirement("ci", "quality", expected_source_identity="github-app:x"),)
    )
    receipt = assess_promotion(_identity(), policy, [_receipt(None)])
    assert receipt.reason_code is PromotionReason.REQUIRED_CHECK_FAILED


def test_matching_source_identity_is_eligible() -> None:
    policy = PromotionPolicy(
        required_gates=(GateRequirement("ci", "quality", expected_source_identity="github-app:github-actions:15368"),)
    )
    receipt = assess_promotion(_identity(), policy, [_receipt("github-app:github-actions:15368")])
    assert receipt.eligible is True


def test_default_requirement_without_expected_source_is_unchanged() -> None:
    policy = PromotionPolicy(required_gates=(GateRequirement("ci", "quality"),))
    assert assess_promotion(_identity(), policy, [_receipt("anything")]).eligible is True
