"""A validly sealed TGL record must also be bound to the task input it claims to evaluate.

The seal proves the record was not edited after sealing. It does not prove the
record belongs to this input or this turn, so the control plane must check that
separately (replay / substitution defense).
"""

from __future__ import annotations

import hashlib

import pytest

from pptl.control_plane import (
    ControlPlane,
    ControlPlaneViolation,
    ControlTask,
    TaskState,
)
from pptl.governance_envelope import GovernanceEnvelope, ResourceBudget
from pptl.triadic_governance_loop import (
    GateRecord,
    GateResult,
    TurnAuditRecord,
    TurnStatus,
)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _record(input_text: str, *, turn_index: int = 1, status: TurnStatus = TurnStatus.PASS) -> TurnAuditRecord:
    audit = TurnAuditRecord(
        session_id="s",
        turn_index=turn_index,
        agent_id="a",
        input_hash=_sha(input_text),
        gate_records=[GateRecord(0, "P-35", "ProcludingPremiseGate", GateResult.PASS)],
        final_status=status,
        timestamp="2026-12-17T00:00:00+00:00",
    )
    audit.seal()
    return audit


def _plane(runner) -> tuple[ControlPlane, ControlTask]:
    envelope = GovernanceEnvelope(
        trace_id="tr",
        task_id="t1",
        budget=ResourceBudget(max_rounds=4, max_nodes=4, max_depth=2, max_concurrency=1),
    )
    plane = ControlPlane(tgl_runner=runner)
    task = ControlTask("t1", envelope)
    plane.submit(task)
    plane.admit("t1")
    plane.begin_evaluation("t1")
    return plane, task


def test_record_for_a_different_input_is_rejected_and_escalates() -> None:
    plane, task = _plane(lambda _text, _ctx: _record("some other input"))
    with pytest.raises(ControlPlaneViolation, match="not bound"):
        plane.evaluate_turn("t1", "the input actually submitted")
    assert task.state is TaskState.ESCALATED
    assert task.last_tgl_status is None
    with pytest.raises(ControlPlaneViolation):
        plane.mark_merge_ready("t1")


def test_replayed_record_with_same_input_but_stale_turn_index_is_rejected() -> None:
    plane, task = _plane(lambda _text, _ctx: _record("x", turn_index=1))
    plane.evaluate_turn("t1", "x")
    assert task.last_tgl_status == "PASS"
    plane.start_expansion("t1")
    plane.begin_evaluation("t1")
    with pytest.raises(ControlPlaneViolation, match="not bound"):
        plane.evaluate_turn("t1", "x")  # runner replays the turn-1 record
    assert task.state is TaskState.ESCALATED


def test_correctly_bound_record_is_still_accepted() -> None:
    plane, task = _plane(lambda text, _ctx: _record(text))
    plane.evaluate_turn("t1", "input")
    plane.mark_merge_ready("t1")
    assert task.state is TaskState.MERGE_READY
