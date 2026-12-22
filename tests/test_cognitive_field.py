import numpy as np
import pytest

from core.cognitive_field import CognitiveFieldController, CognitiveFieldInputError


def test_fail_closed_invalid_inputs():
    controller = CognitiveFieldController([1, 0], [0, 1])
    for invalid in ([], [0, 0], [1], [np.nan, 1], [1, np.inf], [[1, 2]], [1j, 1]):
        with pytest.raises(CognitiveFieldInputError):
            controller.step(invalid)
    for params in ({"niche": []}, {"dt": -1}, {"tau": 2}, {"rho": -0.01},
                   {"gamma": np.nan}, {"lambda_entropy": -1},
                   {"model_drift_factor": np.inf}):
        with pytest.raises(CognitiveFieldInputError):
            controller.step([1, 1], **params)
    with pytest.raises(CognitiveFieldInputError):
        CognitiveFieldController([1, 0], [0, 0])


def test_grad_U_orthogonality_and_matrix_equivalence():
    identity = np.array([2.0, -5.0, 4.0, 3.0])
    x = np.array([-3.0, 1.0, 2.0, 1.0])
    controller = CognitiveFieldController(identity, x)
    p = x / np.linalg.norm(x)
    mu = identity / np.linalg.norm(identity)
    expected = (np.eye(len(x)) - np.outer(p, p)) @ (2 * (p - mu))
    observed = controller.grad_U(x)
    np.testing.assert_allclose(observed, expected, atol=1e-14, rtol=1e-14)
    assert abs(np.dot(p, observed)) < 1e-14


def test_grad_H_matches_finite_difference():
    x = np.array([-2.0, 0.31, -0.7, 4.1])
    h = 1e-6
    basis = h * np.eye(len(x))
    def f(y):
        return np.var(np.log(np.abs(y) + 1e-6))

    estimate = np.array([(f(x + e) - f(x - e)) / (2 * h) for e in basis])
    assert CognitiveFieldController.H(x) == pytest.approx(f(x))
    np.testing.assert_allclose(CognitiveFieldController.grad_H(x), estimate,
                               atol=1e-8, rtol=1e-8)
    assert CognitiveFieldController.grad_H([1.0, 0.0])[1] == 0


def test_dual_anchor_retraction():
    identity = np.array([1.0, 0.0])
    checkpoint = np.array([0.0, 2.0])
    controller = CognitiveFieldController(identity, checkpoint)
    result = controller.step(identity, dt=0, rho=0.75, tau=0.9)
    assert result.retracted
    assert result.numeric_gate_passed
    assert result.checkpoint_cosine_before == pytest.approx(0)
    np.testing.assert_allclose(result.state, 0.25 * identity + 0.75 * checkpoint)
    held = controller.step(checkpoint, dt=0, rho=0.75, tau=0.9)
    assert not held.retracted
    assert held.numeric_gate_passed
    screened_out = controller.step(identity, dt=0, rho=0.05, tau=0.9)
    assert screened_out.retracted
    assert not screened_out.numeric_gate_passed


def test_niche_and_drift_are_independent_of_checkpoint_and_inputs():
    identity = np.array([1.0, 0.0])
    checkpoint = np.array([0.0, 2.0])
    x = np.array([0.6, 1.2])
    controller = CognitiveFieldController(identity, checkpoint)
    baseline = controller.step(x, tau=-1)
    doubled = controller.step(x, tau=-1, model_drift_factor=2)
    validator = controller.step(x, tau=-1, niche="validator")
    np.testing.assert_allclose(doubled.state - x, 2 * (baseline.state - x))
    assert not np.allclose(baseline.state, validator.state)
    np.testing.assert_array_equal(x, [0.6, 1.2])
    np.testing.assert_array_equal(checkpoint, [0.0, 2.0])


def test_large_finite_vectors_normalize_and_overflow_fails_closed():
    controller = CognitiveFieldController([1e308, 1e308], [1e308, 1e308])
    assert controller.step([1e308, 1e308], dt=0).numeric_gate_passed
    with pytest.raises(CognitiveFieldInputError):
        controller.step([1, 2], gamma=1e308, model_drift_factor=1e308, dt=4)


def test_exact_checkpoint_cosine_at_strict_threshold():
    controller = CognitiveFieldController([1, 1], [1, 1])
    result = controller.step([1, 1], dt=0, tau=1)
    assert result.checkpoint_cosine_before == 1.0
    assert result.checkpoint_cosine_after == 1.0
    assert not result.retracted
    assert result.numeric_gate_passed

    perpendicular = controller.step([1, -1], dt=0, rho=0.1, tau=1)
    assert perpendicular.retracted
    assert perpendicular.checkpoint_cosine_after < 1
    assert not perpendicular.numeric_gate_passed

def test_v11_direction_contract_and_energy():
    from core.cognitive_field import MIN_VECTOR_NORM

    controller = CognitiveFieldController([2, 0], [1, 0])
    assert controller.U([1, 0]) == 0.0
    assert controller.U([-1, 0]) == 4.0
    assert controller.U([0, -1]) == 2.0
    x = np.array([-3.0, 4.0])
    assert controller.U(x) == pytest.approx(2 * (1 - x[0] / np.linalg.norm(x)))
    with pytest.raises(CognitiveFieldInputError, match="L2 norm"):
        controller.U([np.nextafter(MIN_VECTOR_NORM, 0), 0])
    assert controller.U([MIN_VECTOR_NORM, 0]) == 0.0
    assert controller.U([0.8 * MIN_VECTOR_NORM, 0.8 * MIN_VECTOR_NORM]) < 1.0
    with pytest.raises(CognitiveFieldInputError, match="L2 norm"):
        CognitiveFieldController([1e-308, 1e-308], [1, 0])


def test_v11_rho_limits_and_degenerate_blend():
    controller = CognitiveFieldController([1, 0], [0, 2])
    disabled = controller.step([1, 0], dt=0, rho=0, tau=1)
    assert not disabled.retracted and not disabled.numeric_gate_passed
    np.testing.assert_array_equal(disabled.state, [1, 0])
    full = controller.step([1, 0], dt=0, rho=1, tau=1)
    assert full.retracted and full.numeric_gate_passed
    np.testing.assert_array_equal(full.state, [0, 2])
    opposite = controller.step([0, -2], dt=0, rho=1, tau=-1)
    assert opposite.checkpoint_cosine_before == -1
    assert not opposite.retracted and opposite.numeric_gate_passed
    with pytest.raises(CognitiveFieldInputError, match="L2 norm"):
        controller.step([0, -2], dt=0, rho=0.5, tau=0.5)
    np.testing.assert_array_equal(
        controller.step([1, 1], gamma=0, lambda_entropy=0, rho=0).state, [1, 1]
    )


def test_v11_receipt_decision_and_metrics_without_vector_payload():
    from dataclasses import asdict
    from core.cognitive_field import CognitiveFieldEvaluationContext, CognitiveFieldValidator

    validator = CognitiveFieldValidator(CognitiveFieldController([1, 0], [0, 2]))
    x = np.array([1.0, 0.0])
    ctx = CognitiveFieldEvaluationContext(dt=0, rho=1, tau=1, evidence_refs=("fixture",))
    receipt = validator.evaluate(x, ctx)
    assert receipt == validator.evaluate(x, ctx)
    assert receipt.decision == "PASS"
    assert receipt.identity_energy == 0
    assert receipt.entropy_proxy == pytest.approx(CognitiveFieldController.H(x))
    assert receipt.identity_gradient_norm == 0
    assert receipt.entropy_gradient_norm >= 0
    assert receipt.checkpoint_cosine_before == 0
    assert receipt.checkpoint_cosine_after == 1
    assert receipt.threshold_crossed and receipt.retraction_triggered
    assert receipt.finite and receipt.dimension_valid and not receipt.near_zero
    assert receipt.dimension == 2 and receipt.parameters.rho == 1
    assert receipt.evidence_refs == ("fixture",)
    assert not any(isinstance(value, np.ndarray) for value in asdict(receipt).values())
    np.testing.assert_array_equal(x, [1, 0])


def test_v11_receipt_failure_paths():
    from core.cognitive_field import CognitiveFieldEvaluationContext, CognitiveFieldValidator

    validator = CognitiveFieldValidator(CognitiveFieldController([1, 0], [1, 0]))
    assert validator.evaluate([1]).dimension_valid is False
    assert validator.evaluate([]).decision == "FAIL"
    assert validator.evaluate([1, np.nan]).finite is False
    tiny = validator.evaluate([0, 1e-9])
    assert tiny.decision == "INCONCLUSIVE" and tiny.near_zero is True
    assert tiny.identity_energy is None
    for ctx in (
        CognitiveFieldEvaluationContext(formula_version="unsupported"),
        CognitiveFieldEvaluationContext(rho=1.1),
        CognitiveFieldEvaluationContext(gamma=-0.01),
        CognitiveFieldEvaluationContext(model_drift_factor=0),
    ):
        assert validator.evaluate([1, 0], ctx).decision == "FAIL"
    miss = validator.evaluate([-1, 0], CognitiveFieldEvaluationContext(dt=0, rho=0, tau=0))
    assert miss.decision == "FAIL" and miss.retraction_triggered is False
    assert miss.threshold_crossed is True
    degenerate = validator.evaluate([-1, 0], CognitiveFieldEvaluationContext(dt=0, rho=0.5, tau=0))
    assert degenerate.decision == "INCONCLUSIVE" and degenerate.near_zero is True
