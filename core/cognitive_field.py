"""Isolated R1-inspired numerical field. No production hooks or state writes.

Coefficients are engineering defaults, not a verified transcription of the
historical simulator. This is a deterministic geometry screen, not validation.
"""
from dataclasses import dataclass
from typing import Literal
from types import MappingProxyType

import numpy as np

COGNITIVE_FIELD_FORMULA_VERSION = "1.1"
MIN_VECTOR_NORM = 1e-8
_EPS = 1e-6


class CognitiveFieldInputError(ValueError):
    """The numeric field cannot safely process the supplied input."""


class _NearZeroVectorError(CognitiveFieldInputError):
    """Direction is undefined by the field's norm contract."""


class _NonFiniteVectorError(CognitiveFieldInputError):
    """A vector contains non-finite values."""


class _VectorDimensionError(CognitiveFieldInputError):
    """A vector is not nonempty, one-dimensional and shape-compatible."""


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
    if x.ndim != 1 or not x.size:
        raise _VectorDimensionError(f"{name} must be a nonempty one-dimensional vector")
    if not np.isfinite(x).all():
        raise _NonFiniteVectorError(f"{name} must be finite")
    return x


def _require_direction(x, name):
    # Compare the scaled norm to the cutoff without squaring tiny values or
    # forming a potentially unrepresentable L2 norm of a large finite vector.
    scale = np.max(np.abs(x))
    if scale == 0 or (
        scale < MIN_VECTOR_NORM
        and scale < MIN_VECTOR_NORM / np.linalg.norm(x / scale)
    ):
        raise _NearZeroVectorError(f"{name} L2 norm is below {MIN_VECTOR_NORM:g}")


def _field_vector(value, name):
    x = _vector(value, name)
    _require_direction(x, name)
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
        raise _VectorDimensionError(f"{name} dimension mismatch")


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

    All field vectors need a float64 L2 norm of at least MIN_VECTOR_NORM;
    smaller vectors have no direction in this contract. An isolated zero
    coordinate is allowed. No automatic renormalization of step output occurs.

    Retraction is tested on the candidate after the finite Euler update, not
    on the incoming state. The numeric gate checks the post-retraction
    checkpoint cosine against tau; it implies neither identity preservation
    nor semantic correctness. No finite step is assumed to preserve norms.
    """

    def __init__(self, mu_I, x_ckpt, *, niche="observer", model_drift_factor=1.0):
        identity = _field_vector(mu_I, "mu_I")
        checkpoint = _field_vector(x_ckpt, "x_ckpt")
        _same_shape(identity, checkpoint, "x_ckpt")
        self._identity = _unit(identity)
        self._checkpoint = checkpoint.copy()
        self._checkpoint_direction = _unit(checkpoint)
        self._identity.setflags(write=False)
        self._checkpoint.setflags(write=False)
        self._checkpoint_direction.setflags(write=False)
        self._profile(niche)
        self._niche = niche
        self._drift = _scalar(model_drift_factor, "model_drift_factor", 0, strict=True)

    @staticmethod
    def _profile(niche):
        if not isinstance(niche, str) or niche not in NICHE_PROFILES:
            raise CognitiveFieldInputError("unknown niche")
        return NICHE_PROFILES[niche]

    def U(self, x):
        """Return the squared distance between normalized x and identity."""
        x = _field_vector(x, "x")
        _same_shape(x, self._identity, "mu_I")
        difference = _unit(x) - self._identity
        return float(np.clip(np.dot(difference, difference), 0.0, 4.0))

    def grad_U(self, x):
        """Return the sphere-tangent projection in O(n), not a dense matrix."""
        x = _field_vector(x, "x")
        _same_shape(x, self._identity, "mu_I")
        p = _unit(x)
        residual = 2 * (p - self._identity)
        return residual - p * np.dot(p, residual)

    @staticmethod
    def H(x):
        x = _field_vector(x, "x")
        return float(np.var(np.log(np.abs(x) + _EPS)))

    @staticmethod
    def grad_H(x):
        """Euclidean gradient away from coordinate zeros; use zero at cusps.

        The sign(0)=0 convention is the symmetric subgradient of the absolute
        value term, not a claim that a classical derivative exists there.
        """
        x = _field_vector(x, "x")
        amplitude = np.abs(x) + _EPS
        logs = np.log(amplitude)
        return (2.0 / x.size) * (logs - logs.mean()) * np.sign(x) / amplitude

    def _parameters(self, *, dt=1.0, niche=None, model_drift_factor=None,
                    gamma=None, lambda_entropy=None, tau=None, rho=None):
        niche = self._niche if niche is None else niche
        p = self._profile(niche)
        dt = _scalar(dt, "dt", 0)
        drift = self._drift if model_drift_factor is None else _scalar(
            model_drift_factor, "model_drift_factor", 0, strict=True
        )
        gamma = _scalar(p.gamma if gamma is None else gamma, "gamma", 0)
        entropy = _scalar(p.lambda_entropy if lambda_entropy is None else lambda_entropy,
                          "lambda_entropy", 0)
        tau = _scalar(p.tau if tau is None else tau, "tau", -1, 1)
        rho = _scalar(p.rho if rho is None else rho, "rho", 0, 1)
        return CognitiveFieldParameters(niche, dt, drift, gamma, entropy, tau, rho)

    def step(self, x, *, dt=1.0, niche=None, model_drift_factor=None,
             gamma=None, lambda_entropy=None, tau=None, rho=None):
        """One Euler update and optional retraction; rho=0 disables the blend.

        The model drift factor scales both drift gains, not tau or rho.
        """
        x = _vector(x, "x")
        _same_shape(x, self._identity, "mu_I")
        _require_direction(x, "x")
        params = self._parameters(
            dt=dt, niche=niche, model_drift_factor=model_drift_factor,
            gamma=gamma, lambda_entropy=lambda_entropy, tau=tau, rho=rho,
        )
        return self._step(x, params)

    def _step(self, x, params):
        dt, drift = params.dt, params.model_drift_factor
        gamma, entropy = params.gamma, params.lambda_entropy
        tau, rho = params.tau, params.rho
        try:
            with np.errstate(over="raise", invalid="raise"):
                if dt == 0 or (gamma == 0 and entropy == 0):
                    candidate = x.copy()
                else:
                    candidate = x - dt * drift * (
                        gamma * self.grad_U(x) + entropy * self.grad_H(x)
                    )
                candidate = _field_vector(candidate, "Euler candidate")
                before = _cosine(candidate, self._checkpoint_direction)
                retracted = before < tau and rho > 0
                state = ((1 - rho) * candidate + rho * self._checkpoint
                         if retracted else candidate)
                state = _field_vector(state, "field result")
                after = _cosine(state, self._checkpoint_direction)
        except FloatingPointError as exc:
            raise _NonFiniteVectorError("non-finite field update") from exc
        return FieldStepResult(state, retracted, after >= tau, before, after)


@dataclass(frozen=True)
class CognitiveFieldParameters:
    niche: str
    dt: float
    model_drift_factor: float
    gamma: float
    lambda_entropy: float
    tau: float
    rho: float


@dataclass(frozen=True)
class CognitiveFieldEvaluationContext:
    formula_version: str = COGNITIVE_FIELD_FORMULA_VERSION
    niche: str | None = None
    dt: float = 1.0
    model_drift_factor: float | None = None
    gamma: float | None = None
    lambda_entropy: float | None = None
    tau: float | None = None
    rho: float | None = None
    caller: str = ""
    scope: str = ""
    evidence_refs: tuple[str, ...] = ()


@dataclass(frozen=True)
class CognitiveFieldDiagnosticReceipt:
    decision: Literal["PASS", "FAIL", "INCONCLUSIVE"]
    reason: str
    formula_version: str = COGNITIVE_FIELD_FORMULA_VERSION
    dimension: int | None = None
    dimension_valid: bool | None = None
    finite: bool | None = None
    near_zero: bool | None = None
    identity_energy: float | None = None
    entropy_proxy: float | None = None
    identity_gradient_norm: float | None = None
    entropy_gradient_norm: float | None = None
    checkpoint_cosine_before: float | None = None
    checkpoint_cosine_after: float | None = None
    threshold_crossed: bool | None = None
    retraction_triggered: bool | None = None
    parameters: CognitiveFieldParameters | None = None
    caller: str = ""
    scope: str = ""
    evidence_refs: tuple[str, ...] = ()


class CognitiveFieldValidator:
    """Evaluate only numeric geometry. PASS does not permit writes or promotion.

    The receipt omits raw/normalized vectors and update states. The caller
    owns deadline enforcement and integration; this synchronous helper does
    not create worker threads, persist receipts, or access external systems.
    """

    def __init__(self, controller: CognitiveFieldController):
        self._controller = controller

    def evaluate(
        self, candidate, context: CognitiveFieldEvaluationContext | None = None,
    ) -> CognitiveFieldDiagnosticReceipt:
        if context is None:
            context = CognitiveFieldEvaluationContext()
        if (not isinstance(context, CognitiveFieldEvaluationContext)
                or not isinstance(context.formula_version, str)
                or not isinstance(context.caller, str)
                or not isinstance(context.scope, str)
                or not isinstance(context.evidence_refs, tuple)
                or not all(isinstance(ref, str) for ref in context.evidence_refs)):
            return CognitiveFieldDiagnosticReceipt("FAIL", "invalid evaluation context")
        fields = dict(caller=context.caller, scope=context.scope, evidence_refs=context.evidence_refs)
        if context.formula_version != COGNITIVE_FIELD_FORMULA_VERSION:
            return CognitiveFieldDiagnosticReceipt("FAIL", "incompatible formula version", **fields)
        try:
            x = _vector(candidate, "x")
            fields.update(dimension=x.size, finite=True)
            _same_shape(x, self._controller._identity, "mu_I")
            fields["dimension_valid"] = True
            params = self._controller._parameters(
                dt=context.dt, niche=context.niche, model_drift_factor=context.model_drift_factor,
                gamma=context.gamma, lambda_entropy=context.lambda_entropy,
                tau=context.tau, rho=context.rho,
            )
            fields["parameters"] = params
            _require_direction(x, "x")
            fields.update(
                near_zero=False,
                identity_energy=self._controller.U(x),
                entropy_proxy=self._controller.H(x),
                identity_gradient_norm=float(np.linalg.norm(self._controller.grad_U(x))),
                entropy_gradient_norm=float(np.linalg.norm(self._controller.grad_H(x))),
            )
            result = self._controller._step(x, params)
            fields.update(
                checkpoint_cosine_before=result.checkpoint_cosine_before,
                checkpoint_cosine_after=result.checkpoint_cosine_after,
                threshold_crossed=result.checkpoint_cosine_before < params.tau,
                retraction_triggered=result.retracted,
            )
            decision = "PASS" if result.numeric_gate_passed else "FAIL"
            reason = "checkpoint threshold met" if result.numeric_gate_passed else "checkpoint threshold not met"
        except _VectorDimensionError as exc:
            fields["dimension_valid"] = False
            decision, reason = "FAIL", str(exc)
        except _NonFiniteVectorError as exc:
            fields["finite"] = False
            decision, reason = "FAIL", str(exc)
        except _NearZeroVectorError as exc:
            fields["near_zero"] = True
            decision, reason = "INCONCLUSIVE", str(exc)
        except CognitiveFieldInputError as exc:
            decision, reason = "FAIL", str(exc)
        except (MemoryError, TimeoutError):
            decision, reason = "FAIL", "diagnostic could not complete within resources"
        return CognitiveFieldDiagnosticReceipt(decision, reason, **fields)
