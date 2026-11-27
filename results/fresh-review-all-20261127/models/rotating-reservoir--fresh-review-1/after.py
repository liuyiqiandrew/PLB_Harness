"""Stationary predictions for the finite-contact rotor calorimeter.

The implementation uses a Galerkin representation in products of normalized
Hermite polynomials.  The two velocities are written in the motor frame,
``V=s*v`` and ``G=s*g``.  In these coordinates the thermostat target is the
fixed value ``angular_speed`` and a motor switch is the simultaneous sign
change ``(V,G) -> (-V,-G)``.

The matrices below are matrices of the backward generator: a column is the
coefficient vector of the image of one basis function.  This convention makes
stationary expectations a left null vector of the generator and lets the
Poisson equations be used directly for the cumulant rates.
"""

from functools import lru_cache

import numpy as np
from numpy.polynomial.hermite import hermgauss
from numpy.polynomial.laguerre import laggauss
from scipy.linalg import solve


RATE = 3.6
FIELDS = (
    "angular_speed",
    "flip_rate",
    "temperature_a",
    "temperature_b",
    "flux_fraction",
    "relaxation_rate",
)
STATISTICS = ("mean", "noise", "third_cumulant")


def normalized_hermites(z, degree):
    """Return normalized probabilists' Hermite polynomials at ``z``."""
    z = np.asarray(z)
    h = np.zeros((z.size, degree + 1))
    h[:, 0] = 1.0
    if degree:
        h[:, 1] = z
    for n in range(1, degree):
        h[:, n + 1] = (z * h[:, n] - np.sqrt(n) * h[:, n - 1]) / np.sqrt(n + 1)
    return h


@lru_cache(maxsize=64)
def collision_weak_matrix(degree, variance=1.6, quadrature=None):
    """Matrix for ``|V-G| [f(G,V)-f(V,G)]`` in the Hermite basis.

    Rotate to independent variables ``t=(V+G)/sqrt(2)`` and
    ``z=(V-G)/sqrt(2)``.  The absolute value is handled by the change of
    variable ``z=+/-sqrt(2*variance*y)`` and Gauss--Laguerre quadrature.  The
    remaining Gaussian integral is Gauss--Hermite quadrature.
    """
    degree = int(degree)
    q = int(quadrature if quadrature is not None else degree + 8)
    th, tw = hermgauss(q)
    yl, yw = laggauss(q)

    # The quadrature nodes below are distributed according to two independent
    # N(0, variance) variables.  The factor in ``weights`` includes |V-G|.
    t = np.sqrt(2.0 * variance) * th[None, :]
    blocks = []
    swapped = []
    weights = []
    for sign in (-1.0, 1.0):
        z = sign * np.sqrt(2.0 * variance * yl[:, None])
        v = (t + z) / np.sqrt(2.0)
        g = (t - z) / np.sqrt(2.0)
        hv = normalized_hermites(v.ravel() / np.sqrt(variance), degree)
        hg = normalized_hermites(g.ravel() / np.sqrt(variance), degree)
        basis = (hv[:, :, None] * hg[:, None, :]).reshape(q * q, -1)
        basis_swap = (hg[:, :, None] * hv[:, None, :]).reshape(q * q, -1)
        blocks.append(basis)
        swapped.append(basis_swap)
        # Hermite weights include 1/sqrt(pi) for t.  After the z change of
        # variable, |V-G| dz contributes sqrt(variance)/sqrt(pi) per sign.
        weights.append((np.sqrt(variance) / np.pi * yw[:, None] * tw[None, :]).ravel())

    basis = np.concatenate(blocks, axis=0)
    jump = np.concatenate(swapped, axis=0) - basis
    weight = np.concatenate(weights)
    matrix = basis.T @ (weight[:, None] * jump)

    # This is a useful check on both the quadrature normalization and the
    # exchange rule: the flux swap generator is self-adjoint here.
    if not np.allclose(matrix, matrix.T, rtol=2e-8, atol=2e-8):
        raise RuntimeError("collision quadrature lost exchange symmetry")
    return matrix


def _index(width, n, m):
    return n * width + m


def _multiplication_g(width, variance):
    """Matrix for multiplication by G."""
    size = width * width
    out = np.zeros((size, size))
    for n in range(width):
        for m in range(width):
            j = _index(width, n, m)
            if m:
                out[_index(width, n, m - 1), j] = np.sqrt(variance * m)
            if m + 1 < width:
                out[_index(width, n, m + 1), j] = np.sqrt(variance * (m + 1))
    return out


def _derivative_g(width, variance):
    """Matrix for differentiation with respect to G."""
    size = width * width
    out = np.zeros((size, size))
    for n in range(width):
        for m in range(1, width):
            out[_index(width, n, m - 1), _index(width, n, m)] = np.sqrt(m / variance)
    return out


def _g_squared(width, variance):
    """Exact projected matrix for multiplication by G squared."""
    size = width * width
    out = np.zeros((size, size))
    for n in range(width):
        for m in range(width):
            j = _index(width, n, m)
            out[j, j] = variance * (2 * m + 1)
            if m >= 2:
                out[_index(width, n, m - 2), j] = variance * np.sqrt(m * (m - 1))
            if m + 2 < width:
                out[_index(width, n, m + 2), j] = variance * np.sqrt((m + 1) * (m + 2))
    return out


def _build_generator(angular_speed, flip_rate, temperature_a, temperature_b,
                     flux_fraction, relaxation_rate, drag, degree):
    """Build the backward generator and the two heat insertion operators."""
    omega = float(angular_speed)
    flip = float(flip_rate)
    ta = float(temperature_a)
    tb = float(temperature_b)
    eta = float(flux_fraction)
    lam = float(relaxation_rate)
    gamma = float(drag)
    width = int(degree) + 1
    size = width * width
    variance = max(ta, tb, omega * omega, 1e-12)

    L = np.zeros((size, size))
    for n in range(width):
        for m in range(width):
            j = _index(width, n, m)

            # OU parts, expressed relative to N(0, variance).
            L[j, j] -= gamma * n + lam * m
            if n >= 2:
                L[_index(width, n - 2, m), j] += (
                    gamma * (ta / variance - 1.0) * np.sqrt(n * (n - 1))
                )
            if m >= 2:
                L[_index(width, n, m - 2), j] += (
                    lam * (tb / variance - 1.0) * np.sqrt(m * (m - 1))
                )
            if m >= 1:
                L[_index(width, n, m - 1), j] += lam * omega * np.sqrt(m / variance)

            # Motor switches reverse both motor-frame velocities.
            parity = (-1) ** (n + m)
            L[j, j] += flip * (parity - 1.0)

            # Constant part of the collision clock and its velocity exchange.
            L[j, j] -= RATE * (1.0 - eta)
            L[_index(width, m, n), j] += RATE * (1.0 - eta)

    if eta:
        L += RATE * eta * collision_weak_matrix(degree, variance)

    G = _multiplication_g(width, variance)
    dG = _derivative_g(width, variance)
    G2 = _g_squared(width, variance)
    identity = np.eye(size)
    relative_square = G2 - 2.0 * omega * G + omega * omega * identity

    # A1 f = a f + b*sigma_g*f_G.  The second term is the shared-Wiener
    # cross term and is essential for both noise and the third cumulant.
    A1 = lam * (relative_square - tb * identity) - 2.0 * lam * tb * (G - omega * identity) @ dG
    A2 = 2.0 * lam * tb * relative_square
    return L, A1, A2, variance


def _stationary_expectations(L):
    """Return the normalized left null vector of a backward generator."""
    size = L.shape[0]
    system = L.T.copy()
    target = np.zeros(size)
    # The constant basis coefficient is the expectation of 1 and is fixed to
    # one.  The first row of L.T is replaced by this normalization equation.
    system[0, :] = 0.0
    system[0, 0] = 1.0
    target[0] = 1.0
    return solve(system, target, check_finite=False)


def _poisson_solution(L, p, rhs):
    """Solve L r = rhs with the stationary normalization p.r = 0."""
    system = L.copy()
    target = np.asarray(rhs, dtype=float).copy()
    system[0, :] = p
    target[0] = 0.0
    return solve(system, target, check_finite=False)


def _cumulants(angular_speed, flip_rate, temperature_a, temperature_b,
               flux_fraction, relaxation_rate, drag, degree=18,
               detector_contrast=0.0):
    """Calculate mean, variance and third cumulant rates."""
    L, A1, A2, _ = _build_generator(
        angular_speed, flip_rate, temperature_a, temperature_b,
        flux_fraction, relaxation_rate, drag, degree
    )
    p = _stationary_expectations(L)
    size = L.shape[0]
    one = np.zeros(size)
    one[0] = 1.0

    k1 = float(p @ (A1 @ one))
    r1 = _poisson_solution(L, p, k1 * one - A1 @ one)

    # Rapid independent detector phase leaves A1 unchanged and multiplies the
    # instantaneous quadratic variation by the phase average of w^2.
    gain2 = 1.0 + 0.5 * float(detector_contrast) ** 2
    A2mix = gain2 * A2
    k2 = float(p @ (2.0 * A1 @ r1 + A2mix @ one))
    r2 = _poisson_solution(
        L, p, k2 * one + 2.0 * k1 * r1 - 2.0 * A1 @ r1 - A2mix @ one
    )
    k3 = float(p @ (3.0 * A1 @ r2 + 3.0 * A2mix @ r1))
    return {"mean": k1, "noise": k2, "third_cumulant": k3}


@lru_cache(maxsize=512)
def _cached_cumulants(angular_speed, flip_rate, temperature_a, temperature_b,
                      flux_fraction, relaxation_rate, drag, contrast):
    # The relative-speed hazard has a cusp at V=G.  A modestly larger basis
    # than is needed for the smooth OU part materially improves convergence
    # of the third cumulant at large flux fractions, while remaining cheap
    # enough for a prediction list.
    return _cumulants(
        angular_speed, flip_rate, temperature_a, temperature_b,
        flux_fraction, relaxation_rate, drag, degree=32,
        detector_contrast=contrast,
    )


def calibration_mean(e, drag):
    """Exact calibration mean from the two quadratic stationary moments."""
    lam = float(e["relaxation_rate"])
    ta = float(e["temperature_a"])
    tb = float(e["temperature_b"])
    conductance = float(drag) * lam * RATE / (
        2.0 * float(drag) * lam + RATE * (float(drag) + lam)
    )
    return conductance * (ta - tb)


def fit_drag(records):
    """Weighted through-origin calibration fit, constrained to the prior."""
    if not records:
        raise ValueError("at least one calibration record is required")
    lam = float(records[0]["input"]["relaxation_rate"])
    xs = []
    ys = []
    for record in records:
        inp = record["input"]
        if not np.isclose(float(inp["relaxation_rate"]), lam):
            raise ValueError("calibration records must share relaxation_rate")
        if (abs(float(inp["angular_speed"])) > 1e-14 or
                abs(float(inp["flux_fraction"])) > 1e-14):
            raise ValueError("records are not calibration settings")
        sigma = float(record["sigma"])
        if sigma <= 0:
            raise ValueError("calibration uncertainties must be positive")
        xs.append((float(inp["temperature_a"]) - float(inp["temperature_b"])) / sigma)
        ys.append(float(record["value"]) / sigma)
    x = np.asarray(xs)
    y = np.asarray(ys)
    if not np.any(x):
        raise ValueError("calibration temperatures have no contrast")
    conductance = float(x @ y / (x @ x))
    denominator = lam * RATE - conductance * (2.0 * lam + RATE)
    if abs(denominator) < 1e-14:
        raise ValueError("calibration conductance cannot identify drag")
    drag = conductance * RATE * lam / denominator
    return float(np.clip(drag, 0.4, 1.1))


@lru_cache(maxsize=1024)
def readout(angular_speed, flip_rate, temperature_a, temperature_b,
            flux_fraction, relaxation_rate, statistic, drag):
    """Cached ungated readout helper."""
    if statistic not in STATISTICS:
        raise ValueError("unknown calorimeter statistic")
    if statistic == "mean" and flux_fraction == 0.0 and angular_speed == 0.0:
        return float(calibration_mean({
            "temperature_a": temperature_a,
            "temperature_b": temperature_b,
            "relaxation_rate": relaxation_rate,
        }, drag))
    return float(_cached_cumulants(
        angular_speed, flip_rate, temperature_a, temperature_b,
        flux_fraction, relaxation_rate, drag, 0.0
    )[statistic])


@lru_cache(maxsize=512)
def angular_readouts(temperature_a, temperature_b, relaxation_rate,
                     flux_fraction, contrast, harmonic, drag):
    """Cached rapid-phase-mixed detector readouts."""
    # ``harmonic`` is intentionally accepted for the documented API.  It
    # drops out of the independently mixed phase approximation.
    del harmonic
    return _cached_cumulants(
        0.0, 1.0, temperature_a, temperature_b, flux_fraction,
        relaxation_rate, drag, contrast
    )


def predict_at(experiments, drag):
    if drag is None:
        raise ValueError("fit must be called before predict")
    result = []
    for experiment in experiments:
        statistic = experiment.get("statistic", "mean")
        contrast = float(experiment.get("detector_contrast", 0.0))
        if contrast != 0.0:
            if float(experiment["angular_speed"]) != 0.0:
                raise ValueError("angularly gated preparations require zero flow")
            values = angular_readouts(
                float(experiment["temperature_a"]),
                float(experiment["temperature_b"]),
                float(experiment["relaxation_rate"]),
                float(experiment["flux_fraction"]),
                contrast,
                int(experiment.get("detector_harmonic", 1)),
                float(drag),
            )
            if statistic not in STATISTICS:
                raise ValueError("unknown calorimeter statistic")
            result.append(values[statistic])
        else:
            result.append(readout(
                *(float(experiment[field]) for field in FIELDS),
                statistic,
                float(drag),
            ))
    return np.asarray(result, dtype=float)


class Model:
    def __init__(self):
        self.drag = None

    def fit(self, records):
        self.drag = fit_drag(records)
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.drag)
