"""Experimental v1.2 trajectory replay; no production, persistent breaker or I/O.

Keep v1.1 controller and validator semantics unchanged. Each invocation owns
its counters; no externally supplied breaker, decisions or mutable history.
"""
from dataclasses import asdict, dataclass

import numpy as np

from .cognitive_field import (
    CognitiveFieldController, CognitiveFieldInputError, _field_vector, _vector,
    _scalar, _same_shape, _unit,
)

REPLAY_VERSION = "1.2-experimental-clipped-replay"
MAX_STEPS = 128


@dataclass(frozen=True)
class ReplayPolicy:
    max_grad_U: float = 1.0
    max_grad_H: float = 1.0
    reverse_cos_threshold: float = -0.5
    max_reverse: int = 3
    max_stall: int = 5
    energy_tol: float = 1e-12
    damp_factor: float = 0.5
    min_scale: float = 1.0 / 16.0


def _integer(value, name, maximum):
    if type(value) is not int or not 1 <= value <= maximum:
        raise CognitiveFieldInputError(f"invalid {name}")
    return value


def _clip_factor(gradient, maximum):
    """Exact max-norm clip, including a zero gradient; no artificial floor."""
    g = _vector(gradient, "gradient")
    # Tiny but valid gradients are not field states; do not apply the state's
    # direction cutoff. Compute the norm through a scaled representation.
    scale = float(np.max(np.abs(g)))
    if scale == 0:
        return 1.0
    nrm_scaled = float(np.linalg.norm(g / scale))
    return 1.0 if scale <= maximum / nrm_scaled else (maximum / scale) / nrm_scaled


def _displacement_direction(x, y):
    """Avoid overflow in the subtraction of opposite large finite vectors."""
    scale = max(float(np.max(np.abs(x))), float(np.max(np.abs(y))))
    delta = y / scale - x / scale
    if not np.any(delta):
        return None
    return _unit(delta)


def _observe(x, candidate, u_before, u_after, previous_direction,
             reverse_count, stall_count, *, reverse_threshold, energy_tol):
    direction = _displacement_direction(x, candidate)
    cosine = None
    if direction is not None and previous_direction is not None:
        cosine = float(np.clip(np.dot(direction, previous_direction), -1, 1))
    # Reversals must be consecutive; stationary updates have their own count.
    reverse_count = reverse_count + 1 if cosine is not None and cosine < reverse_threshold else 0
    # A stationary candidate counts once. Equal energy is non-improvement even
    # when a nonzero displacement occurs (e.g. incompatible dual anchors).
    stalled = direction is None or u_after >= u_before - energy_tol
    stall_count = stall_count + 1 if stalled else 0
    return direction, cosine, reverse_count, stall_count


def run_clipped_replay(controller, x, *, steps=16, policy=ReplayPolicy(),
                       dt=1.0, niche=None, model_drift_factor=None,
                       gamma=None, lambda_entropy=None, tau=None, rho=None):
    """Return scalar trajectory diagnostics, never a vector or write authority.

    Each attempt uses the previous counters to damp its Euler step, then
    observes the actual post-checkpoint candidate. An opened circuit or a
    failed numeric gate retains the last accepted replay state. A completed
    budget is not a convergence or semantic-success claim.
    """
    if type(controller) is not CognitiveFieldController or type(policy) is not ReplayPolicy:
        raise CognitiveFieldInputError("invalid replay controller or policy")
    steps = _integer(steps, "steps", MAX_STEPS)
    max_reverse = _integer(policy.max_reverse, "max_reverse", MAX_STEPS)
    max_stall = _integer(policy.max_stall, "max_stall", MAX_STEPS)
    max_u = _scalar(policy.max_grad_U, "max_grad_U", 0, strict=True)
    max_h = _scalar(policy.max_grad_H, "max_grad_H", 0, strict=True)
    threshold = _scalar(policy.reverse_cos_threshold, "reverse_cos_threshold", -1, 0)
    tol = _scalar(policy.energy_tol, "energy_tol", 0)
    beta = _scalar(policy.damp_factor, "damp_factor", 0, 1, strict=True)
    floor = _scalar(policy.min_scale, "min_scale", 0, 1, strict=True)
    params = controller._parameters(dt=dt, niche=niche, model_drift_factor=model_drift_factor,
                                    gamma=gamma, lambda_entropy=lambda_entropy, tau=tau, rho=rho)
    state = _field_vector(x, "x").copy()
    _same_shape(state, controller._identity, "mu_I")
    previous = None
    reverses = stalls = accepted = 0
    trace = []
    status, reason = "BUDGET_COMPLETE", "bounded replay completed"
    energy = controller.U(state)
    for index in range(steps):
        # Clip each gradient, then scale its coefficient. This is algebraically
        # equivalent to using the clipped vector in the unchanged v1.1 update.
        damp = max(floor, beta ** max(reverses, stalls))
        gu, gh = controller.grad_U(state), controller.grad_H(state)
        su, sh = _clip_factor(gu, max_u), _clip_factor(gh, max_h)
        try:
            result = controller.step(
                state, dt=params.dt * damp, model_drift_factor=params.model_drift_factor,
                niche=params.niche, gamma=params.gamma * su,
                lambda_entropy=params.lambda_entropy * sh, tau=params.tau, rho=params.rho,
            )
            candidate_energy = controller.U(result.state)
        except CognitiveFieldInputError:
            trace.append({"step": index + 1, "damping_scale": damp,
                          "grad_scale_U": su, "grad_scale_H": sh,
                          "identity_energy_before": energy, "accepted": False,
                          "numeric_gate_passed": None, "reason": "invalid numeric update"})
            status, reason = "FAIL", "invalid numeric update"
            break
        direction, cosine, next_reverses, next_stalls = _observe(
            state, result.state, energy, candidate_energy, previous, reverses, stalls,
            reverse_threshold=threshold, energy_tol=tol,
        )
        opens = next_reverses >= max_reverse or next_stalls >= max_stall
        take = bool(result.numeric_gate_passed and not opens)
        trace.append({
            "step": index + 1, "damping_scale": damp, "grad_scale_U": su, "grad_scale_H": sh,
            "grad_norm_U_raw": float(np.linalg.norm(gu)), "grad_norm_H_raw": float(np.linalg.norm(gh)),
            "identity_energy_before": energy, "identity_energy_candidate": candidate_energy,
            "checkpoint_cosine_after": result.checkpoint_cosine_after,
            "numeric_gate_passed": result.numeric_gate_passed,
            "retracted": result.retracted, "direction_cosine": cosine,
            "reverse_count": next_reverses, "stall_count": next_stalls,
            "accepted": take,
        })
        if not result.numeric_gate_passed:
            status, reason = "FAIL", "checkpoint threshold not met"
            break
        if opens:
            status, reason = "HOLD", "oscillation or non-improvement limit"
            break
        state, energy = result.state, candidate_energy
        previous, reverses, stalls = direction, next_reverses, next_stalls
        accepted += 1
    return {
        "formula_version": REPLAY_VERSION, "status": status, "reason": reason,
        "accepted_steps": accepted, "attempted_steps": len(trace),
        "circuit_open": status == "HOLD",
        "parameters": asdict(params),
        "policy": {"max_grad_U": max_u, "max_grad_H": max_h,
                   "reverse_cos_threshold": threshold, "max_reverse": max_reverse,
                   "max_stall": max_stall, "energy_tol": tol, "damp_factor": beta,
                   "min_scale": floor, "step_budget": steps},
        "final_identity_energy": energy, "final_entropy_proxy": controller.H(state),
        "trace": trace, "production_integration": False, "write_action": None,
    }
