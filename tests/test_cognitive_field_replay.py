import numpy as np
import pytest

from core.cognitive_field import CognitiveFieldController, CognitiveFieldInputError
from core.cognitive_field_replay import ReplayPolicy, _clip_factor, _observe, run_clipped_replay


@pytest.mark.parametrize("gradient,cap", [
    ([3.0, 4.0], 2.0), ([0.0, 0.0], 1.0), ([1e-20, 0.0], 1.0),
    ([1e308, 1e308], 1.0),
])
def test_gradient_cap_preserves_direction_and_finite_output(gradient, cap):
    g = np.array(gradient)
    factor = _clip_factor(g, cap)
    assert 0 <= factor <= 1
    clipped = g * factor
    assert np.isfinite(clipped).all()
    assert np.linalg.norm(clipped) <= cap + 1e-12
    if np.array_equal(g, [3, 4]):
        np.testing.assert_allclose(clipped, [1.2, 1.6])
    if np.array_equal(g, [1e-20, 0]):
        assert factor == 1


def test_stationary_stall_counts_once_and_opens_without_state_pollution():
    c = CognitiveFieldController([1, 0], [1, 0])
    x = np.array([1., 0])
    kw = dict(dt=0, steps=5, policy=ReplayPolicy(max_stall=2, damp_factor=.5))
    first = run_clipped_replay(c, x, **kw)
    assert first["status"] == "HOLD"
    assert first["accepted_steps"] == 1
    assert [row["stall_count"] for row in first["trace"]] == [1, 2]
    assert [row["damping_scale"] for row in first["trace"]] == [1, .5]
    assert not first["trace"][-1]["accepted"]
    assert run_clipped_replay(c, x, **kw) == first
    np.testing.assert_array_equal(x, [1., 0])
    assert first["write_action"] is None


def test_reversal_observed_on_post_update_direction_and_resets():
    x, y = np.array([1., 0]), np.array([0., 1])
    prev = np.array([1., -1.]) / np.sqrt(2)
    direction, cos, rev, stall = _observe(x, y, 2, 1, prev, 1, 3,
                                           reverse_threshold=-.5, energy_tol=1e-12)
    assert cos == pytest.approx(-1)
    assert rev == 2 and stall == 0
    _, cos, rev, _ = _observe(x, y, 2, 1, direction, rev, stall,
                                reverse_threshold=-.5, energy_tol=1e-12)
    assert cos == pytest.approx(1) and rev == 0


def test_conflicting_checkpoint_energy_growth_is_not_accepted_on_open():
    c = CognitiveFieldController([1, 0], [-1, 0])
    r = run_clipped_replay(c, [1, 0], dt=0, rho=1, tau=.5, steps=2,
                           policy=ReplayPolicy(max_stall=1))
    assert r["status"] == "HOLD" and r["accepted_steps"] == 0
    assert r["trace"][0]["identity_energy_candidate"] == 4
    assert r["final_identity_energy"] == 0
    assert r["trace"][0]["numeric_gate_passed"] is True


def test_missed_checkpoint_cannot_be_pass_or_advance():
    c = CognitiveFieldController([1, 0], [0, 1])
    r = run_clipped_replay(c, [1, 0], dt=0, rho=.01, tau=.9)
    assert r["status"] == "FAIL"
    assert r["accepted_steps"] == 0
    assert r["trace"][0]["checkpoint_cosine_after"] < .9
    assert r["final_identity_energy"] == 0


@pytest.mark.parametrize("kw", [
    {"steps": 0}, {"steps": 129}, {"steps": True},
    {"policy": ReplayPolicy(max_grad_U=0)}, {"policy": ReplayPolicy(max_grad_H=np.inf)},
    {"policy": ReplayPolicy(max_reverse=-1)}, {"policy": ReplayPolicy(max_stall=1.5)},
    {"policy": ReplayPolicy(reverse_cos_threshold=.5)},
    {"policy": ReplayPolicy(damp_factor=0)}, {"policy": ReplayPolicy(min_scale=2)},
    {"tau": 2}, {"rho": -1},
])
def test_invalid_policy_and_parameters_fail_closed(kw):
    c = CognitiveFieldController([1, 0], [1, 0])
    with pytest.raises(CognitiveFieldInputError):
        run_clipped_replay(c, [1., 0], **kw)


def test_replay_receipt_no_vectors_and_same_as_v11_when_no_clip():
    c = CognitiveFieldController([1, 0], [1, 0])
    x = [1., .5]
    orig = c.step(x, gamma=.1, lambda_entropy=.05, tau=-1)
    r = run_clipped_replay(c, x, steps=1, gamma=.1, lambda_entropy=.05, tau=-1,
                           policy=ReplayPolicy(max_grad_U=1e6, max_grad_H=1e6))
    assert r["status"] == "BUDGET_COMPLETE"
    assert r["final_identity_energy"] == pytest.approx(c.U(orig.state))
    assert r["final_entropy_proxy"] == pytest.approx(c.H(orig.state))
    assert r["trace"][0]["grad_scale_U"] == r["trace"][0]["grad_scale_H"] == 1
    assert not any(isinstance(v, np.ndarray) for v in r.values())


def test_replay_opens_after_two_real_consecutive_reversals():
    c = CognitiveFieldController([1, 0], [1, 0])
    report = run_clipped_replay(c, [.1, 1.], steps=12, gamma=1, lambda_entropy=0,
                                tau=-1, rho=0, policy=ReplayPolicy(max_reverse=2, max_stall=10))
    assert report["status"] == "HOLD"
    assert report["attempted_steps"] == 5
    assert report["accepted_steps"] == 4
    assert report["trace"][-1]["reverse_count"] == 2
    assert report["trace"][-1]["damping_scale"] == .5
    assert report["trace"][-1]["accepted"] is False
    assert report["final_identity_energy"] == report["trace"][-2]["identity_energy_candidate"]


def test_near_coordinate_entropy_gradient_is_clipped_without_changing_original():
    c = CognitiveFieldController([1, 0], [1, 0])
    x = [1e-6, 1.]
    baseline = c.step(x, gamma=0, lambda_entropy=.08, tau=-1, rho=0)
    report = run_clipped_replay(c, x, steps=1, gamma=0, lambda_entropy=.08, tau=-1, rho=0)
    row = report["trace"][0]
    assert row["grad_norm_H_raw"] > 1e6
    assert row["grad_scale_H"] < 1e-6
    expected = c.step(x, gamma=0, lambda_entropy=.08 * row["grad_scale_H"], tau=-1, rho=0)
    assert report["final_entropy_proxy"] == pytest.approx(c.H(expected.state))
    assert np.linalg.norm(baseline.state - x) > 1e5
    assert np.linalg.norm(expected.state - x) <= .08 + 1e-12


def test_bad_update_counts_attempt_and_preserves_last_accepted_state():
    c = CognitiveFieldController([1, 0], [1, 0])
    r = run_clipped_replay(c, [0, 1], steps=1, gamma=1e308,
                           model_drift_factor=1e308, tau=-1)
    assert r["status"] == "FAIL" and r["attempted_steps"] == 1
    assert r["accepted_steps"] == 0 and r["final_identity_energy"] == 2


def test_parallel_replays_do_not_share_breaker_state():
    from concurrent.futures import ThreadPoolExecutor
    c = CognitiveFieldController([1, 0], [1, 0])

    def run():
        return run_clipped_replay(c, [1, 0], dt=0, steps=5, policy=ReplayPolicy(max_stall=2))

    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(lambda _: run(), range(8)))
    assert all(record == records[0] for record in records)
    assert records[0]["status"] == "HOLD"


@pytest.mark.parametrize("bad", [
    np.array([1+2j, 3+4j]), np.array([1, 2], dtype=object), ["1", "2"],
    [1, np.inf], [1, np.nan], [], [[1, 2]], [0, 0], [1e-9, 0],
])
def test_replay_rejects_invalid_vectors_without_replacing_existing_anchor(bad):
    c = CognitiveFieldController([1, 0], [1, 0])
    with pytest.raises(CognitiveFieldInputError):
        run_clipped_replay(c, bad)
