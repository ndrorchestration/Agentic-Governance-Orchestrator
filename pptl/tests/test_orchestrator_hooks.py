"""OrchestratorConfig can carry TGL hooks, so the wrapper can pass without mutating orch.tgl."""

from pptl.orchestrator import IntegratedOrchestrator, OrchestratorConfig
from pptl.triadic_governance_loop import GateResult, TGLHooks, TurnStatus


def _all_pass_hooks(**overrides) -> TGLHooks:
    ok = lambda _text, _ctx: GateResult.PASS  # noqa: E731
    values = dict(
        premise_check_fn=lambda _text, _invariant: True,
        scpe_fn=ok,
        pdmal_fn=ok,
        demijoul_fn=ok,
        kappa_fn=ok,
        sentinel_fn=ok,
        phi_closure_fn=ok,
        hpg_fn=ok,
        apogee_fn=ok,
        herald_fn=ok,
    )
    values.update(overrides)
    return TGLHooks(**values)


def test_hooks_in_config_allow_a_turn_to_pass() -> None:
    orch = IntegratedOrchestrator(OrchestratorConfig(session_id="s", hooks=_all_pass_hooks()))
    result = orch.orchestrate_turn("hello", "t1")
    assert result.final_status is TurnStatus.PASS
    assert result.tgl_passed is True


def test_a_killing_hook_from_config_blocks_the_turn() -> None:
    hooks = _all_pass_hooks(sentinel_fn=lambda _t, _c: GateResult.KILL)
    result = IntegratedOrchestrator(OrchestratorConfig(session_id="s", hooks=hooks)).orchestrate_turn("hello", "t1")
    assert result.final_status is TurnStatus.KILL
    assert result.tgl_passed is False
    assert result.response is None


def test_partial_hooks_still_escalate_not_pass() -> None:
    hooks = TGLHooks(scpe_fn=lambda _t, _c: GateResult.PASS)
    result = IntegratedOrchestrator(OrchestratorConfig(session_id="s", hooks=hooks)).orchestrate_turn("hello", "t1")
    assert result.final_status is TurnStatus.ESCALATE
    assert result.tgl_passed is False


def test_explicit_config_premise_check_overrides_hook_premise_check() -> None:
    seen = []

    def explicit(_text, _invariant):
        seen.append("explicit")
        return True

    def hook(_text, _invariant):
        seen.append("hook")
        return True

    hooks = _all_pass_hooks(premise_check_fn=hook)
    IntegratedOrchestrator(OrchestratorConfig(session_id="s", premise_check_fn=explicit, hooks=hooks)).orchestrate_turn(
        "hello", "t1"
    )
    assert seen and set(seen) == {"explicit"}
