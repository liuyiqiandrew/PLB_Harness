"""Transient conducting flow in an insulating rectangular duct.

The velocity is expanded in the (weighted) orthonormal sine basis from the
derivation supplied with the task.  Only modes with even ``m+n`` are needed:
the pressure forcing starts in the odd--odd sector and the magnetic operator
preserves this sector (the oblique-field term changes both parities).
"""

from functools import lru_cache

import numpy as np
from scipy.linalg import eigh
from scipy.optimize import minimize_scalar


WIDTH, HEIGHT = 0.012, 0.008
DENSITY, CONDUCTIVITY = 1000.0, 1.0e5
X_MODES, Y_MODES = 40, 56
VISCOSITY_RANGE = (0.006, 0.018)


def derivative_overlap(target, source):
    """Return ``<psi_target, d(psi_source)/dx>`` without the length factor."""

    target = np.asarray(target, dtype=float)[:, None]
    source = np.asarray(source, dtype=float)[None, :]
    denominator = target * target - source * source
    opposite = ((target + source) % 2) == 1
    return np.divide(4.0 * target * source, denominator,
                     out=np.zeros_like(denominator), where=opposite)


@lru_cache(maxsize=4)
def operators(nx=X_MODES, ny=Y_MODES):
    """Construct the retained basis and the two magnetic quadratic forms."""

    mm, nn = np.meshgrid(np.arange(1, nx + 1), np.arange(1, ny + 1),
                         indexing="ij")
    retained = ((mm + nn) % 2) == 0
    m = mm[retained].astype(int)
    n = nn[retained].astype(int)
    count = len(m)

    wave2 = (m * np.pi / WIDTH) ** 2 + (n * np.pi / HEIGHT) ** 2
    forcing = np.where((m % 2 == 1) & (n % 2 == 1),
                       8.0 / (np.pi ** 2 * m * n), 0.0)

    electric_modes = 400
    qx = np.zeros((count, count), dtype=float)
    qy = np.zeros((count, count), dtype=float)

    for fixed_n in np.unique(n):
        ids = np.flatnonzero(n == fixed_n)
        target = np.arange(1, electric_modes + 1)
        overlap = derivative_overlap(target, m[ids]) / WIDTH
        denominator = ((target * np.pi / WIDTH) ** 2
                       + (fixed_n * np.pi / HEIGHT) ** 2)
        qx[np.ix_(ids, ids)] = overlap.T @ (overlap / denominator[:, None])

    for fixed_m in np.unique(m):
        ids = np.flatnonzero(m == fixed_m)
        target = np.arange(1, electric_modes + 1)
        overlap = derivative_overlap(target, n[ids]) / HEIGHT
        denominator = ((fixed_m * np.pi / WIDTH) ** 2
                       + (target * np.pi / HEIGHT) ** 2)
        qy[np.ix_(ids, ids)] = overlap.T @ (overlap / denominator[:, None])

    # Build both derivatives on the common, opposite-parity intermediate
    # grid.  This directly assembles the oblique-field cross term.
    intermediate = ((mm + nn) % 2) == 1
    pm = mm[intermediate].astype(int)
    pn = nn[intermediate].astype(int)
    intermediate_count = len(pm)
    dx = np.zeros((intermediate_count, count), dtype=float)
    dy = np.zeros((intermediate_count, count), dtype=float)

    for i in range(intermediate_count):
        same_n = np.flatnonzero(n == pn[i])
        if len(same_n):
            dx[i, same_n] = derivative_overlap(
                np.array([pm[i]]), m[same_n])[0] / WIDTH
        same_m = np.flatnonzero(m == pm[i])
        if len(same_m):
            dy[i, same_m] = derivative_overlap(
                np.array([pn[i]]), n[same_m])[0] / HEIGHT

    inverse_laplacian = 1.0 / ((pm * np.pi / WIDTH) ** 2
                               + (pn * np.pi / HEIGHT) ** 2)
    cross = dx.T @ (inverse_laplacian[:, None] * dy)
    cross += dy.T @ (inverse_laplacian[:, None] * dx)

    return m, n, wave2, forcing, qx, qy, cross


@lru_cache(maxsize=128)
def spectrum(viscosity, bx, by, nx=X_MODES, ny=Y_MODES):
    """Return eigenpairs for the dynamically reachable modal blocks."""

    m, n, wave2, forcing, qx, qy, cross = operators(nx, ny)
    magnetic = bx * bx * qx + by * by * qy + bx * by * cross
    operator = np.diag((viscosity / DENSITY) * wave2)
    operator += (CONDUCTIVITY / DENSITY) * magnetic

    if bx == 0.0 and by == 0.0:
        ids = np.arange(len(m))
        return [(ids, np.diag(operator).copy(),
                 np.eye(len(ids)), forcing.copy())]

    if bx == 0.0:
        # Qy preserves m.  A fixed odd m block contains every n.
        groups = [np.flatnonzero(m == fixed)
                  for fixed in np.unique(m[m % 2 == 1])]
    elif by == 0.0:
        # Qx preserves n.  A fixed odd n block contains every m.
        groups = [np.flatnonzero(n == fixed)
                  for fixed in np.unique(n[n % 2 == 1])]
    else:
        groups = [np.arange(len(m))]

    result = []
    for ids in groups:
        rates, vectors = eigh(operator[np.ix_(ids, ids)],
                              check_finite=False,
                              overwrite_a=False)
        result.append((ids, rates, vectors, vectors.T @ forcing[ids]))
    return result


def _modal_value(experiment, viscosity):
    """Compute the unit-pressure-gradient modal response."""

    bx = float(experiment["magnetic_x"])
    by = float(experiment["magnetic_y"])
    time = float(experiment["time"])
    if time == 0.0:
        return 0.0
    m, n, _, forcing, *_ = operators()

    if experiment["observable"] == "mean":
        observation = forcing
    else:
        observation = (2.0 * np.sin(m * np.pi * float(experiment["x"]))
                       * np.sin(n * np.pi * float(experiment["y"])))

    value = 0.0
    for ids, rates, vectors, projected_forcing in spectrum(
            float(viscosity), bx, by):
        response = -np.expm1(-rates * time) / rates * projected_forcing
        amplitudes = vectors @ response
        value += float(observation[ids] @ amplitudes)
    return value


class Model:
    def __init__(self):
        self.viscosity = None

    def fit(self, records):
        """Fit the single viscosity using the supplied Gaussian errors."""

        records = list(records)
        if not records:
            raise ValueError("at least one calibration record is required")

        experiments = [record["input"] for record in records]
        measured = np.asarray([record["value"] for record in records],
                              dtype=float)
        errors = np.asarray([record["sigma"] for record in records],
                            dtype=float)
        if (not np.isfinite(measured).all()
                or not np.isfinite(errors).all()
                or (errors <= 0.0).any()):
            raise ValueError("calibration values and sigma must be finite, "
                             "with sigma > 0")
        prediction_cache = {}

        def objective(viscosity):
            viscosity = float(viscosity)
            if viscosity not in prediction_cache:
                prediction_cache[viscosity] = np.asarray([
                    float(e["pressure_gradient"]) / DENSITY
                    * _modal_value(e, viscosity) for e in experiments
                ])
            residual = ((prediction_cache[viscosity] - measured) / errors)
            return float(residual @ residual)

        result = minimize_scalar(objective, bounds=VISCOSITY_RANGE,
                                 method="bounded",
                                 options={"xatol": 2e-10, "maxiter": 80})
        candidates = [(float(result.fun), float(result.x)),
                      (objective(VISCOSITY_RANGE[0]), VISCOSITY_RANGE[0]),
                      (objective(VISCOSITY_RANGE[1]), VISCOSITY_RANGE[1])]
        _, best_viscosity = min(candidates, key=lambda item: item[0])
        self.viscosity = best_viscosity
        return self

    def predict(self, experiments):
        """Predict mean or point velocity in metres per second."""

        if self.viscosity is None:
            raise RuntimeError("fit must be called before predict")

        output = []
        for experiment in experiments:
            value = _modal_value(experiment, self.viscosity)
            output.append(float(experiment["pressure_gradient"]) / DENSITY
                          * value)
        return np.asarray(output, dtype=float)
