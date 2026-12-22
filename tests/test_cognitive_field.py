import numpy as np
import pytest

from core.cognitive_field import CognitiveFieldController, CognitiveFieldInputError


def test_fail_closed_invalid_inputs():
    controller = CognitiveFieldController([1, 0], [0, 1])
    for invalid in ([], [0, 0], [1], [np.nan, 1], [1, np.inf], [[1, 2]], [1j, 1]):
        with pytest.raises(CognitiveFieldInputError):
            controller.step(invalid)
    for params in ({"niche": []}, {"dt": -1}, {"tau": 2}, {"rho": 0},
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
