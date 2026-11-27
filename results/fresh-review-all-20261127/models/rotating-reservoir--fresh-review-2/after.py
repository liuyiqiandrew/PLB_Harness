"""Prediction model for the finite-contact rotor calorimeter.

The implementation uses a Hermite-Galerkin representation of the backward
generator.  In the variables ``V=s*v`` and ``G=s*g`` the motor target is
always +angular_speed; a motor flip changes both variables' signs.
"""

from functools import lru_cache

import numpy as np
from numpy.polynomial.hermite import hermgauss
from numpy.polynomial.laguerre import laggauss
from scipy.linalg import solve


RATE = 3.6
FIELDS = (
    "angular_speed", "flip_rate", "temperature_a", "temperature_b",
    "flux_fraction", "relaxation_rate",
)
STATISTICS = ("mean", "noise", "third_cumulant")


def normalized_hermites(z, degree):
    """Return orthonormal probabilists' Hermite polynomials at *z*."""
    z = np.asarray(z)
    h = np.zeros((z.size, degree + 1))
    h[:, 0] = 1.0
    if degree:
        h[:, 1] = z
    for n in range(1, degree):
        h[:, n + 1] = (z * h[:, n] - np.sqrt(n) * h[:, n - 1]) / np.sqrt(n + 1)
    return h


@lru_cache(maxsize=8)
def collision_weak_matrix(degree, variance=1.6, quadrature=None):
    """Matrix of ``|V-G| (f(V,G swapped)-f(V,G))`` in a Hermite basis."""
    degree = int(degree)
    variance = float(variance)
    q = int(quadrature or (degree + 6))
    th, tw = hermgauss(q)
    yl, yw = laggauss(q)
    t = np.sqrt(2.0 * variance) * th[None, :]
    blocks = []
    swapped_blocks = []
    weights = []
    for sign in (-1.0, 1.0):
        z = sign * np.sqrt(2.0 * variance * yl[:, None])
        v = (t + z) / np.sqrt(2.0)
        g = (t - z) / np.sqrt(2.0)
        hv = normalized_hermites((v / np.sqrt(variance)).ravel(), degree)
        hg = normalized_hermites((g / np.sqrt(variance)).ravel(), degree)
        b = (hv[:, :, None] * hg[:, None, :]).reshape(q * q, -1)
        bs = (hg[:, :, None] * hv[:, None, :]).reshape(q * q, -1)
        blocks.append(b)
        swapped_blocks.append(bs)
        weights.append((np.sqrt(variance) / np.pi * yw[:, None] * tw[None, :]).ravel())
    b = np.concatenate(blocks, axis=0)
    jump = np.concatenate(swapped_blocks, axis=0) - b
    w = np.concatenate(weights)
    matrix = b.T @ (w[:, None] * jump)
    if not np.allclose(matrix, matrix.T, atol=2e-9, rtol=2e-9):
        raise ArithmeticError("collision quadrature lost symmetry")
    return matrix


def _basis_matrices(degree, variance):
    """Multiplication and derivative matrices for the tensor Hermite basis."""
    n = int(degree) + 1
    size = n * n
    mv = np.zeros((size, size))
    mg = np.zeros((size, size))
    dg = np.zeros((size, size))

    def ix(i, j):
        return i * n + j

    sv = np.sqrt(float(variance))
    for i in range(n):
        for j in range(n):
            col = ix(i, j)
            if i:
                mv[ix(i - 1, j), col] = sv * np.sqrt(i)
            if i + 1 < n:
                mv[ix(i + 1, j), col] = sv * np.sqrt(i + 1)
            if j:
                mg[ix(i, j - 1), col] = sv * np.sqrt(j)
                dg[ix(i, j - 1), col] = np.sqrt(j / float(variance))
            if j + 1 < n:
                mg[ix(i, j + 1), col] = sv * np.sqrt(j + 1)
    return mv, mg, dg


def _stationary_solve(L):
    """Solve p L=0 with p[constant]=1, returning p as a column vector."""
    system = L.T.copy()
    system[0, :] = 0.0
    system[0, 0] = 1.0
    rhs = np.zeros(L.shape[0])
    rhs[0] = 1.0
    return solve(system, rhs, check_finite=False)


def _poisson_solve(L, p, rhs):
    """Solve L r=rhs with stationary normalization p.r=0."""
    system = L.copy()
    target = np.asarray(rhs, dtype=complex if np.iscomplexobj(rhs) else float).copy()
    system[0, :] = p
    target[0] = 0.0
    return solve(system, target, check_finite=False)


@lru_cache(maxsize=8)
def _operators(angular_speed, flip_rate, temperature_a, temperature_b,
               flux_fraction, relaxation_rate, drag, degree):
    """Build L, B, D and the stationary functional for one preparation."""
    omega = float(angular_speed)
    flip = float(flip_rate)
    ta = float(temperature_a)
    tb = float(temperature_b)
    eta = float(flux_fraction)
    lam = float(relaxation_rate)
    gamma = float(drag)
    degree = int(degree)
    variance = max(ta, tb)
    width = degree + 1
    size = width * width

    def ix(i, j):
        return i * width + j

    L = np.zeros((size, size), dtype=float)
    for i in range(width):
        for j in range(width):
            col = ix(i, j)
            L[col, col] -= gamma * i + lam * j
            L[col, col] += flip * ((-1.0) ** (i + j) - 1.0)
            if i >= 2:
                L[ix(i - 2, j), col] += gamma * (ta / variance - 1.0) * np.sqrt(i * (i - 1))
            if j >= 2:
                L[ix(i, j - 2), col] += lam * (tb / variance - 1.0) * np.sqrt(j * (j - 1))
            if j >= 1:
                L[ix(i, j - 1), col] += lam * omega / np.sqrt(variance) * np.sqrt(j)
            L[col, col] -= RATE * (1.0 - eta)
            L[ix(j, i), col] += RATE * (1.0 - eta)
    if eta:
        L += RATE * eta * collision_weak_matrix(degree, variance)

    mv, mg, dg = _basis_matrices(degree, variance)
    identity = np.eye(size)
    relative = mg - omega * identity
    relative2 = relative @ relative
    # B f = a f + b*sigma_B*d_g f; D f=b^2 f.
    B = lam * (relative2 - tb * identity) - 2.0 * lam * tb * (relative @ dg)
    D = 2.0 * lam * tb * relative2

    p = _stationary_solve(L)
    constant = np.zeros(size)
    constant[0] = 1.0
    return L, B, D, p, constant, B[:, 0]


@lru_cache(maxsize=2048)
def _cumulant_values(angular_speed, flip_rate, temperature_a, temperature_b,
                     flux_fraction, relaxation_rate, drag, degree,
                     detector_m2):
    """Cached scalar form of :func:`_cumulants`.

    All three cumulants share the same stationary solve and Poisson solves.
    Keeping this cache separate from ``readout`` is important because a
    prediction list is allowed to request several statistics for one setup.
    """
    e = dict(zip(FIELDS, (angular_speed, flip_rate, temperature_a,
                          temperature_b, flux_fraction, relaxation_rate)))
    args = tuple(float(e[name]) for name in FIELDS) + (float(drag), int(degree))
    L, B, D, p, constant, a = _operators(*args)
    D_eff = float(detector_m2) * D
    mean = float(np.real(p @ a))
    r1 = _poisson_solve(L, p, mean * constant - a)
    c2 = float(np.real(p @ (2.0 * B @ r1 + D_eff[:, 0])))
    r2 = _poisson_solve(
        L, p,
        c2 * constant + 2.0 * mean * r1 - 2.0 * B @ r1 - D_eff[:, 0],
    )
    c3 = float(np.real(3.0 * (p @ (B @ r2 + D_eff @ r1))))
    return mean, c2, c3


def _cumulants(e, drag, degree=22, detector_m2=1.0):
    """Calculate mean, variance rate, and third cumulant rate."""
    args = tuple(float(e[name]) for name in FIELDS) + (
        float(drag), int(degree), float(detector_m2))
    values = _cumulant_values(*args)
    return dict(zip(STATISTICS, values))


def calibration_mean(e, drag):
    """Exact calibration mean from the two second-moment balance equations."""
    lam = float(e["relaxation_rate"])
    return (float(drag) * lam * RATE /
            (2.0 * float(drag) * lam + RATE * (float(drag) + lam)) *
            (float(e["temperature_a"]) - float(e["temperature_b"])))


def fit_drag(records):
    """Weighted through-origin conductance fit and physical clipping."""
    if not records:
        raise ValueError("at least one calibration record is required")
    lam = float(records[0]["input"]["relaxation_rate"])
    xs = []
    ys = []
    for record in records:
        inp = record["input"]
        if float(inp["relaxation_rate"]) != lam:
            raise ValueError("calibration relaxation_rate must be common")
        sigma = float(record["sigma"])
        if sigma <= 0.0:
            raise ValueError("calibration uncertainties must be positive")
        x = float(inp["temperature_a"]) - float(inp["temperature_b"])
        xs.append(x / sigma)
        ys.append(float(record["value"]) / sigma)
    xs = np.asarray(xs)
    ys = np.asarray(ys)
    denom = float(xs @ xs)
    if denom == 0.0:
        raise ValueError("calibration has no temperature contrast")
    conductance = float((xs @ ys) / denom)
    denominator = lam * RATE - conductance * (2.0 * lam + RATE)
    if denominator == 0.0:
        raise ValueError("calibration conductance cannot be inverted")
    drag = conductance * lam * RATE / denominator
    return float(np.clip(drag, 0.4, 1.1))


@lru_cache(maxsize=1024)
def readout(angular_speed, flip_rate, temperature_a, temperature_b,
            flux_fraction, relaxation_rate, statistic, drag):
    if statistic not in STATISTICS:
        raise ValueError("unknown calorimeter statistic")
    e = dict(zip(FIELDS, (angular_speed, flip_rate, temperature_a,
                          temperature_b, flux_fraction, relaxation_rate)))
    if statistic == "mean" and float(flux_fraction) == 0.0 and float(angular_speed) == 0.0:
        return float(calibration_mean(e, drag))
    # The relative-speed part of the collision operator is only piecewise
    # smooth (because of ``abs(v-g)``).  A somewhat higher order expansion is
    # therefore useful even though the OU part of the generator is exactly
    # polynomial.  Degree 40 keeps the truncation error small at the edges of
    # the documented temperature and relaxation-rate ranges.
    degree = 10 if float(flux_fraction) == 0.0 else 40
    return float(_cumulants(e, drag, degree=degree)[statistic])


def predict_at(experiments, drag):
    if drag is None:
        raise RuntimeError("fit must be called before predict")
    result = []
    for original in experiments:
        e = dict(original)
        statistic = e.get("statistic", "mean")
        if statistic not in STATISTICS:
            raise ValueError("unknown calorimeter statistic")
        contrast = float(e.get("detector_contrast", 0.0))
        harmonic_value = e.get("detector_harmonic", 1)
        harmonic = int(harmonic_value)
        if not np.isfinite(contrast) or contrast < 0.0 or contrast > 0.8:
            raise ValueError("detector_contrast is outside its documented range")
        if (not np.isfinite(float(harmonic_value)) or
                float(harmonic_value) != float(harmonic) or
                harmonic not in (1, 2, 3)):
            raise ValueError("detector_harmonic must be 1, 2, or 3")
        if contrast and float(e["angular_speed"]) != 0.0:
            raise ValueError("Angularly gated preparations require zero flow target")
        if contrast:
            # In the documented rapidly mixed phase approximation, <w>=1 and
            # <w^2>=1+contrast^2/2, independent of harmonic number.
            values = _cumulants(
                e, drag, degree=40,
                detector_m2=1.0 + 0.5 * contrast * contrast,
            )
            result.append(values[statistic])
        else:
            result.append(readout(*(float(e[name]) for name in FIELDS),
                                  statistic, float(drag)))
    return np.asarray(result, dtype=float)


class Model:
    def __init__(self):
        self.drag = None

    def fit(self, records):
        self.drag = fit_drag(records)
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.drag)
