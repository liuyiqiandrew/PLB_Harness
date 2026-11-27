"""Finite-contact kinetic model and calorimeter cumulant rates.

The velocity/contact part of the stationary process is represented in a
tensor-product Hermite basis.  The collision operator is projected by
Gaussian quadrature; this is useful here because its flux channel contains
the non-polynomial factor ``abs(v-g)``.  Heat cumulants are then obtained from
the Poisson equations in audit/derivation.md.
"""

from functools import lru_cache

import numpy as np
from numpy.polynomial.hermite import hermgauss
from numpy.polynomial.laguerre import laggauss
from scipy.linalg import solve


RATE = 3.6
DEFAULT_DEGREE = 40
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
    """Return normalized probabilists' Hermite polynomials at *z*."""
    z = np.asarray(z)
    out = np.zeros((z.size, degree + 1))
    out[:, 0] = 1.0
    if degree:
        out[:, 1] = z
    for n in range(1, degree):
        out[:, n + 1] = (z * out[:, n] - np.sqrt(n) * out[:, n - 1]) / np.sqrt(n + 1)
    return out


@lru_cache(maxsize=32)
def collision_weak_matrix(degree, variance=1.6, quadrature=None):
    """Projected matrix for ``abs(v-g)*(f(g,v)-f(v,g))``.

    The Hermite basis is orthonormal for independent N(0, variance)
    variables.  In the coordinates t=(v+g)/sqrt(2), z=(v-g)/sqrt(2),
    Gauss-Hermite handles t and Gauss-Laguerre handles z**2.  Both signs of
    z are included, which is important for retaining the nonsmooth flux
    channel without sampling noise.
    """
    degree = int(degree)
    variance = float(variance)
    q = int(quadrature or (degree + 4))
    th, tw = hermgauss(q)
    yl, yw = laggauss(q)

    t = np.sqrt(2.0 * variance) * th[None, :]
    blocks = []
    jumps = []
    weights = []
    for sign in (-1.0, 1.0):
        z = sign * np.sqrt(2.0 * variance * yl[:, None])
        v = (t + z) / np.sqrt(2.0)
        g = (t - z) / np.sqrt(2.0)
        hv = normalized_hermites(v.ravel() / np.sqrt(variance), degree)
        hg = normalized_hermites(g.ravel() / np.sqrt(variance), degree)
        basis = (hv[:, :, None] * hg[:, None, :]).reshape(q * q, -1)
        swapped = (hg[:, :, None] * hv[:, None, :]).reshape(q * q, -1)
        blocks.append(basis)
        jumps.append(swapped - basis)
        weights.append((np.sqrt(variance) / np.pi * yw[:, None] * tw[None, :]).ravel())

    basis = np.concatenate(blocks)
    jump = np.concatenate(jumps)
    weights = np.concatenate(weights)
    result = basis.T @ (weights[:, None] * jump)
    if not np.allclose(result, result.T, atol=2e-9, rtol=0.0):
        raise RuntimeError("collision quadrature lost swap symmetry")
    return result


def _index(n, m, width):
    return n * width + m


def _build_generator(e, drag, degree, variance):
    """Build the projected backward generator and polynomial operators."""
    ta = float(e["temperature_a"])
    tb = float(e["temperature_b"])
    omega = float(e["angular_speed"])
    lam = float(e["relaxation_rate"])
    eta = float(e["flux_fraction"])
    flip = float(e["flip_rate"])
    degree = int(degree)
    width = degree + 1
    size = width * width

    L = np.zeros((size, size), dtype=float)
    G = np.zeros_like(L)
    G2 = np.zeros_like(L)
    Dg = np.zeros_like(L)

    for n in range(width):
        for m in range(width):
            j = _index(n, m, width)
            L[j, j] -= drag * n + lam * m + flip * (1.0 - (-1.0) ** (n + m)) + RATE * (1.0 - eta)
            if eta != 1.0:
                L[_index(m, n, width), j] += RATE * (1.0 - eta)

            if n >= 2:
                L[_index(n - 2, m, width), j] += drag * (ta / variance - 1.0) * np.sqrt(n * (n - 1))
            if m >= 2:
                L[_index(n, m - 2, width), j] += lam * (tb / variance - 1.0) * np.sqrt(m * (m - 1))
            if m >= 1:
                L[_index(n, m - 1, width), j] += lam * omega / np.sqrt(variance) * np.sqrt(m)

            if m >= 1:
                G[_index(n, m - 1, width), j] = np.sqrt(variance * m)
                Dg[_index(n, m - 1, width), j] = np.sqrt(m / variance)
            if m < degree:
                G[_index(n, m + 1, width), j] = np.sqrt(variance * (m + 1))
            # Projected multiplication by y^2.  This is written directly
            # instead of as G@G so the diagonal contribution from the
            # temporarily omitted h_(degree+1) term is retained at the
            # truncation boundary.
            G2[j, j] = variance * (2.0 * m + 1.0)
            if m >= 2:
                G2[_index(n, m - 2, width), j] = variance * np.sqrt(m * (m - 1))
            if m + 2 < width:
                G2[_index(n, m + 2, width), j] = variance * np.sqrt((m + 1) * (m + 2))

    if eta:
        L += RATE * eta * collision_weak_matrix(degree, variance)
    return L, G, G2, Dg


def _stationary_vector(L):
    """Stationary moments p, normalized by p[constant]=1."""
    system = L.T.copy()
    rhs = np.zeros(L.shape[0])
    system[0, :] = 0.0
    system[0, 0] = 1.0
    rhs[0] = 1.0
    return solve(system, rhs, check_finite=False)


def _heat_operators(e, G, G2, Dg):
    """Return positive-heat operators A and B from the derivation."""
    tb = float(e["temperature_b"])
    lam = float(e["relaxation_rate"])
    omega = float(e["angular_speed"])
    ident = np.eye(G.shape[0])
    relative = G - omega * ident
    relative_square = G2 - 2.0 * omega * G + omega * omega * ident
    A = lam * (relative_square - tb * ident) - 2.0 * lam * tb * relative @ Dg
    B = 2.0 * lam * tb * relative_square
    return A, B


def _poisson_cumulants(e, drag, degree=DEFAULT_DEGREE, phase_second_moment=1.0):
    """Compute mean, variance rate and third cumulant rate."""
    variance = max(float(e["temperature_a"]), float(e["temperature_b"]))
    L, G, G2, Dg = _build_generator(e, float(drag), degree, variance)
    p = _stationary_vector(L)
    constant = np.zeros(L.shape[0])
    constant[0] = 1.0
    A, B = _heat_operators(e, G, G2, Dg)
    B = float(phase_second_moment) * B

    c1 = float(p @ (A @ constant))
    system = L.copy()
    system[0, :] = p

    rhs1 = c1 * constant - A @ constant
    rhs1[0] = 0.0
    r1 = solve(system, rhs1, check_finite=False)
    c2 = float(p @ (2.0 * A @ r1 + B @ constant))

    rhs2 = c2 * constant + 2.0 * c1 * r1 - 2.0 * A @ r1 - B @ constant
    rhs2[0] = 0.0
    r2 = solve(system, rhs2, check_finite=False)
    c3 = float(p @ (3.0 * A @ r2 + 3.0 * B @ r1))
    return {"mean": c1, "noise": c2, "third_cumulant": c3}


def calibration_mean(e, drag):
    """Exact calibration mean from the two coupled kinetic-energy balances."""
    lam = float(e["relaxation_rate"])
    return (
        float(drag)
        * lam
        * RATE
        / (2.0 * float(drag) * lam + RATE * (float(drag) + lam))
        * (float(e["temperature_a"]) - float(e["temperature_b"]))
    )


def fit_drag(records):
    """Weighted least-squares fit and physical clipping of the common drag."""
    if not records:
        raise ValueError("calibration records cannot be empty")
    lam = float(records[0]["input"]["relaxation_rate"])
    if not np.isfinite(lam) or lam <= 0.0:
        raise ValueError("calibration relaxation rate must be positive")
    deltas = []
    values = []
    weights = []
    for record in records:
        inp = record["input"]
        if not np.isclose(float(inp["relaxation_rate"]), lam):
            raise ValueError("calibration relaxation rates must agree")
        sigma = float(record["sigma"])
        if not np.isfinite(sigma) or sigma <= 0.0:
            raise ValueError("calibration uncertainties must be positive")
        ta = float(inp["temperature_a"])
        tb = float(inp["temperature_b"])
        value = float(record["value"])
        if not (np.isfinite(ta) and np.isfinite(tb) and np.isfinite(value)):
            raise ValueError("calibration records must contain finite values")
        deltas.append(ta - tb)
        values.append(value)
        weights.append(1.0 / sigma**2)
    deltas = np.asarray(deltas)
    values = np.asarray(values)
    weights = np.asarray(weights)
    denominator = float(np.sum(weights * deltas**2))
    if denominator == 0.0:
        raise ValueError("calibration temperatures do not identify a conductance")
    conductance = float(np.sum(weights * deltas * values) / denominator)
    denominator = lam * RATE - conductance * (2.0 * lam + RATE)
    if denominator == 0.0:
        raise ValueError("calibration conductance cannot be inverted")
    drag = conductance * lam * RATE / denominator
    return float(np.clip(drag, 0.4, 1.1))


@lru_cache(maxsize=4096)
def readout(
    angular_speed,
    flip_rate,
    temperature_a,
    temperature_b,
    flux_fraction,
    relaxation_rate,
    statistic,
    drag,
):
    if statistic not in STATISTICS:
        raise ValueError(f"unknown calorimeter statistic: {statistic}")
    e = dict(
        angular_speed=float(angular_speed),
        flip_rate=float(flip_rate),
        temperature_a=float(temperature_a),
        temperature_b=float(temperature_b),
        flux_fraction=float(flux_fraction),
        relaxation_rate=float(relaxation_rate),
    )
    if statistic == "mean" and e["flux_fraction"] == 0.0 and e["angular_speed"] == 0.0:
        return float(calibration_mean(e, drag))
    return float(_poisson_cumulants(e, drag)[statistic])


@lru_cache(maxsize=1024)
def angular_readouts(temperature_a, temperature_b, relaxation_rate, flux_fraction, contrast, harmonic, drag):
    """Rapidly mixed angular-detector approximation."""
    del harmonic  # phase averages are independent of the harmonic number
    e = dict(
        angular_speed=0.0,
        flip_rate=1.0,
        temperature_a=float(temperature_a),
        temperature_b=float(temperature_b),
        flux_fraction=float(flux_fraction),
        relaxation_rate=float(relaxation_rate),
    )
    # In the rapid-phase limit the phase average of w is one.  Consequently
    # the drift (the mean heat) is unchanged, while the shared Wiener term is
    # multiplied by E[w**2] = 1 + contrast**2/2.  The harmonic drops out of
    # this phase average, but remains part of the public preparation.
    cumulants = _poisson_cumulants(
        e,
        float(drag),
        phase_second_moment=1.0 + 0.5 * float(contrast) ** 2,
    )
    if float(flux_fraction) == 0.0:
        # This avoids a small Galerkin truncation error in the gated mean and
        # uses the exact two-energy-balance result for this special case.
        cumulants["mean"] = calibration_mean(e, drag)
    return cumulants


def predict_at(experiments, drag):
    if drag is None:
        raise RuntimeError("fit must be called before predict")
    output = []
    for experiment in experiments:
        statistic = experiment.get("statistic", "mean")
        if statistic not in STATISTICS:
            raise ValueError(f"unknown calorimeter statistic: {statistic}")
        contrast = float(experiment.get("detector_contrast", 0.0))
        harmonic = experiment.get("detector_harmonic", 1)
        if not np.isfinite(contrast) or not 0.0 <= contrast <= 0.8:
            raise ValueError("detector_contrast must be in [0, .8]")
        if not isinstance(harmonic, (int, np.integer)) or harmonic not in (1, 2, 3):
            raise ValueError("detector_harmonic must be one of 1, 2 or 3")
        if contrast != 0.0:
            if float(experiment["angular_speed"]) != 0.0:
                raise ValueError("angularly gated preparations require zero flow target")
            values = angular_readouts(
                float(experiment["temperature_a"]),
                float(experiment["temperature_b"]),
                float(experiment["relaxation_rate"]),
                float(experiment["flux_fraction"]),
                contrast,
                int(harmonic),
                float(drag),
            )
            output.append(values[statistic])
        else:
            output.append(
                readout(
                    *(float(experiment[field]) for field in FIELDS),
                    statistic,
                    float(drag),
                )
            )
    return np.asarray(output, dtype=float)


class Model:
    def __init__(self):
        self.drag = None

    def fit(self, records):
        self.drag = fit_drag(records)
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.drag)
