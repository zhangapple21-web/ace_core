"""Isolated R1-inspired numerical field. No production hooks or state writes.

Coefficients are engineering defaults, not a verified transcription of the
historical simulator. This is a deterministic geometry screen, not validation.
"""
from dataclasses import dataclass
from types import MappingProxyType

import numpy as np

_EPS = 1e-6


class CognitiveFieldInputError(ValueError):
    """The numeric field cannot safely process the supplied input."""


@dataclass(frozen=True)
class FieldProfile:
    gamma: float
    lambda_entropy: float
    tau: float
    rho: float


NICHE_PROFILES = MappingProxyType({
    "observer": FieldProfile(0.15, 0.025, 0.70, 0.40),
    "researcher": FieldProfile(0.10, 0.020, 0.55, 0.30),
    "validator": FieldProfile(0.25, 0.030, 0.85, 0.55),
    "archivist": FieldProfile(0.20, 0.030, 0.80, 0.50),
})


@dataclass(frozen=True)
class FieldStepResult:
    state: np.ndarray
    retracted: bool
    numeric_gate_passed: bool
    checkpoint_cosine_before: float
    checkpoint_cosine_after: float


def _vector(value, name):
    try:
        raw = np.asarray(value)
        if raw.dtype.kind not in "iuf":
            raise TypeError
        x = np.asarray(raw, dtype=np.float64)
    except (TypeError, ValueError, OverflowError) as exc:
        raise CognitiveFieldInputError(f"{name} must be a real vector") from exc
    if x.ndim != 1 or not x.size or not np.isfinite(x).all() or not np.any(x):
        raise CognitiveFieldInputError(f"{name} must be finite, nonempty and nonzero")
    return x


def _unit(x):
    scaled = x / np.max(np.abs(x))
    return scaled / np.linalg.norm(scaled)


def _scalar(value, name, lo, hi=np.inf, *, strict=False):
    try:
        raw = np.asarray(value)
        if raw.ndim != 0 or raw.dtype.kind not in "iuf":
            raise TypeError
        n = float(raw)
    except (TypeError, ValueError, OverflowError) as exc:
        raise CognitiveFieldInputError(f"invalid {name}") from exc
    if not np.isfinite(n) or n < lo or n > hi or (strict and n == lo):
        raise CognitiveFieldInputError(f"invalid {name}")
    return n


def _same_shape(x, anchor, name):
    if x.shape != anchor.shape:
        raise CognitiveFieldInputError(f"{name} dimension mismatch")


def _cosine(x, direction):
    unit = _unit(x)
    # Exact equality of normalized directions has an exact geometric cosine.
    # Avoid a false gate failure at tau=1 (or rounding near the endpoints)
    # without relaxing the threshold for genuinely different directions.
    if np.array_equal(unit, direction):
        return 1.0
    if np.array_equal(unit, -direction):
        return -1.0
    return float(np.clip(np.dot(unit, direction), -1.0, 1.0))


class CognitiveFieldController:
    """Use a permanent identity direction and a replaceable local checkpoint.

    Retraction is tested on the candidate after the finite Euler update, not
    on the incoming state. The numeric gate checks the post-retraction
    checkpoint cosine against tau; it implies neither identity preservation
    nor semantic correctness. No finite step is assumed to preserve norms.
    """

    def __init__(self, mu_I, x_ckpt, *, niche="observer", model_drift_factor=1.0):
        identity = _vector(mu_I, "mu_I")
        checkpoint = _vector(x_ckpt, "x_ckpt")
        _same_shape(identity, checkpoint, "x_ckpt")
        self._identity = _unit(identity)
        self._checkpoint = checkpoint.copy()
        self._checkpoint_direction = _unit(checkpoint)
        self._profile(niche)
        self._niche = niche
        self._drift = _scalar(model_drift_factor, "model_drift_factor", 0, strict=True)

    @staticmethod
    def _profile(niche):
        if not isinstance(niche, str) or niche not in NICHE_PROFILES:
            raise CognitiveFieldInputError("unknown niche")
        return NICHE_PROFILES[niche]

    def grad_U(self, x):
        """Return the sphere-tangent projection in O(n), not a dense matrix."""
        x = _vector(x, "x")
        _same_shape(x, self._identity, "mu_I")
        p = _unit(x)
        residual = 2 * (p - self._identity)
        return residual - p * np.dot(p, residual)

    @staticmethod
    def H(x):
        x = _vector(x, "x")
        return float(np.var(np.log(np.abs(x) + _EPS)))

    @staticmethod
    def grad_H(x):
        """Euclidean gradient away from coordinate zeros; use zero at cusps.

        The sign(0)=0 convention is the symmetric subgradient of the absolute
        value term, not a claim that a classical derivative exists there.
        """
        x = _vector(x, "x")
        amplitude = np.abs(x) + _EPS
        logs = np.log(amplitude)
        return (2.0 / x.size) * (logs - logs.mean()) * np.sign(x) / amplitude

    def step(self, x, *, dt=1.0, niche=None, model_drift_factor=None,
             gamma=None, lambda_entropy=None, tau=None, rho=None):
        """Compute one Euler update and, if needed, a checkpoint retraction.

        The model drift factor scales both drift gains, not tau or rho.
        """
        x = _vector(x, "x")
        _same_shape(x, self._identity, "mu_I")
        p = self._profile(self._niche if niche is None else niche)
        dt = _scalar(dt, "dt", 0)
        drift = self._drift if model_drift_factor is None else _scalar(
            model_drift_factor, "model_drift_factor", 0, strict=True
        )
        gamma = _scalar(p.gamma if gamma is None else gamma, "gamma", 0)
        entropy = _scalar(p.lambda_entropy if lambda_entropy is None else lambda_entropy,
                          "lambda_entropy", 0)
        tau = _scalar(p.tau if tau is None else tau, "tau", -1, 1)
        rho = _scalar(p.rho if rho is None else rho, "rho", 0, 1, strict=True)
        try:
            with np.errstate(over="raise", invalid="raise"):
                candidate = x - dt * drift * (gamma * self.grad_U(x) + entropy * self.grad_H(x))
                candidate = _vector(candidate, "candidate")
                before = _cosine(candidate, self._checkpoint_direction)
                retracted = before < tau
                state = ((1 - rho) * candidate + rho * self._checkpoint
                         if retracted else candidate)
                state = _vector(state, "result")
                after = _cosine(state, self._checkpoint_direction)
        except FloatingPointError as exc:
            raise CognitiveFieldInputError("non-finite field update") from exc
        return FieldStepResult(state, retracted, after >= tau, before, after)
