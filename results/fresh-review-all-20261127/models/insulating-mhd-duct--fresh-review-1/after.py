"""Modal solution of the conducting-flow problem in README.md.

The sine basis is orthonormal for the cross-sectional area inner product.
The electrical problem is eliminated through its current streamfunction,
which makes the magnetic contribution a positive semidefinite damping
operator.  The even-even modes are retained as well as the odd-odd modes:
an oblique field couples those two parity sectors through the Bx*By term.
"""

from functools import lru_cache

import numpy as np
from scipy.linalg import eigh
from scipy.optimize import minimize_scalar


WIDTH, HEIGHT = .012, .008
DENSITY, CONDUCTIVITY = 1000., 1e5
X_MODES, Y_MODES = 40, 56
VISCOSITY_RANGE = (0.006, 0.018)


def derivative_overlap(target, source):
    """Area-normalized overlap of sine(target) with d/dx sine(source).

    The factor 1/length is deliberately not included here.  This is the
    dimensionless one-dimensional overlap; callers divide by WIDTH or HEIGHT
    according to the differentiated coordinate.
    """
    target = np.asarray(target, dtype=float)[:, None]
    source = np.asarray(source, dtype=float)[None, :]
    denominator = target * target - source * source
    opposite_parity = ((target + source) % 2 == 1)
    return np.divide(
        4.0 * target * source,
        denominator,
        out=np.zeros_like(denominator),
        where=opposite_parity,
    )


@lru_cache(maxsize=4)
def operators(nx=X_MODES, ny=Y_MODES):
    """Build the retained modes and the three magnetic matrix components."""
    mm, nn = np.meshgrid(
        np.arange(1, nx + 1), np.arange(1, ny + 1), indexing="ij"
    )

    # The pressure forcing is odd-odd.  A magnetic operator preserves the
    # combined parity m+n, while its oblique cross term couples odd-odd to
    # even-even.  The other parity sector can therefore never be populated.
    keep = ((mm + nn) % 2 == 0).ravel()
    m = mm.ravel()[keep].astype(int)
    n = nn.ravel()[keep].astype(int)
    count = len(m)

    wave2 = (m * np.pi / WIDTH) ** 2 + (n * np.pi / HEIGHT) ** 2
    mean = np.where(m % 2 == 1, 8.0 / (np.pi * np.pi * m * n), 0.0)

    qx = np.zeros((count, count), dtype=float)
    qy = np.zeros((count, count), dtype=float)

    # K^{-1} is diagonal in a sine basis.  The derivative expansion is
    # infinite; 400 auxiliary modes makes the omitted tail negligible for
    # the retained source modes (and is inexpensive compared with fitting).
    electric = np.arange(1, 401)
    for fixed_n in np.unique(n):
        ids = np.flatnonzero(n == fixed_n)
        d = derivative_overlap(electric, m[ids]) / WIDTH
        k2 = (electric * np.pi / WIDTH) ** 2 + (fixed_n * np.pi / HEIGHT) ** 2
        qx[np.ix_(ids, ids)] = d.T @ (d / k2[:, None])

    for fixed_m in np.unique(m):
        ids = np.flatnonzero(m == fixed_m)
        d = derivative_overlap(electric, n[ids]) / HEIGHT
        k2 = (fixed_m * np.pi / WIDTH) ** 2 + (electric * np.pi / HEIGHT) ** 2
        qy[np.ix_(ids, ids)] = d.T @ (d / k2[:, None])

    # qxy[i,j] = <Dx psi_i, K^{-1} Dy psi_j>.  The untouched coordinate in
    # each derivative forces the intermediate sine mode to be (m_j,n_i), so
    # this mixed term has a compact exact expression.
    dm = derivative_overlap(m, m)
    dn = derivative_overlap(n, n)
    denominator = (m[None, :] * np.pi / WIDTH) ** 2 + (
        n[:, None] * np.pi / HEIGHT
    ) ** 2
    qxy = dm.T * dn / denominator
    qcross = qxy + qxy.T

    return m, n, wave2, mean, qx, qy, qcross


@lru_cache(maxsize=32)
def spectrum(viscosity, bx, by, nx=X_MODES, ny=Y_MODES):
    """Return modal rates/eigenvectors for one viscosity and field."""
    m, n, wave2, mean, qx, qy, qcross = operators(nx, ny)
    magnetic = bx * bx * qx + by * by * qy + bx * by * qcross
    matrix = np.diag(viscosity / DENSITY * wave2)
    matrix = matrix + CONDUCTIVITY / DENSITY * magnetic

    # Axis-aligned fields leave small independent blocks.  Only blocks with
    # nonzero pressure forcing need to be diagonalized.
    if bx == 0.0 and by == 0.0:
        groups = [np.flatnonzero((m % 2 == 1) & (n % 2 == 1))]
    elif bx == 0.0:
        groups = [
            np.flatnonzero((m == fixed_m) & (m % 2 == 1))
            for fixed_m in np.unique(m[m % 2 == 1])
        ]
    elif by == 0.0:
        groups = [
            np.flatnonzero((n == fixed_n) & (n % 2 == 1))
            for fixed_n in np.unique(n[n % 2 == 1])
        ]
    else:
        groups = [np.arange(len(m))]

    result = []
    for ids in groups:
        values, vectors = eigh(
            matrix[np.ix_(ids, ids)], check_finite=False, driver="evr"
        )
        result.append((ids, values, vectors, vectors.T @ mean[ids]))
    return result


def _integral_factor(rates, time):
    """Compute (1-exp(-rates*time))/rates without small-time cancellation."""
    rates = np.asarray(rates, dtype=float)
    time = float(time)
    out = np.empty_like(rates)
    zero = rates == 0.0
    out[zero] = time
    out[~zero] = -np.expm1(-rates[~zero] * time) / rates[~zero]
    return out


class Model:
    def __init__(self):
        self.viscosity = None

    def fit(self, records):
        """Estimate the shared viscosity by bounded weighted least squares."""
        records = list(records)
        if not records:
            raise ValueError("at least one calibration record is required")

        experiments = [record["input"] for record in records]
        measured = np.asarray([record["value"] for record in records], dtype=float)
        errors = np.asarray([record["sigma"] for record in records], dtype=float)
        if not np.isfinite(measured).all() or not np.isfinite(errors).all():
            raise ValueError("calibration values and sigmas must be finite")
        if np.any(errors <= 0.0):
            raise ValueError("calibration sigmas must be positive")

        def objective(viscosity):
            prediction = self._predict_with_viscosity(experiments, viscosity)
            residual = (prediction - measured) / errors
            return float(residual @ residual)

        result = minimize_scalar(
            objective,
            bounds=VISCOSITY_RANGE,
            method="bounded",
            options={"xatol": 1e-11, "maxiter": 100},
        )
        candidates = [(float(result.fun), float(result.x))]
        candidates.extend((objective(edge), edge) for edge in VISCOSITY_RANGE)
        _, best = min(candidates, key=lambda item: item[0])
        self.viscosity = float(best)
        return self

    def _predict_with_viscosity(self, experiments, viscosity):
        """Prediction implementation shared by fit and the public method."""
        experiments = list(experiments)
        if not experiments:
            return np.empty(0, dtype=float)

        m, n, _, mean, *_ = operators()
        output = np.empty(len(experiments), dtype=float)
        for index, experiment in enumerate(experiments):
            bx = float(experiment["magnetic_x"])
            by = float(experiment["magnetic_y"])
            if experiment["observable"] == "mean":
                observation = mean
            elif experiment["observable"] == "point":
                observation = 2.0 * np.sin(m * np.pi * float(experiment["x"])) * np.sin(
                    n * np.pi * float(experiment["y"])
                )
            else:
                raise ValueError("observable must be 'mean' or 'point'")

            pressure_gradient = float(experiment["pressure_gradient"])
            time = float(experiment["time"])
            # Besides avoiding an eigendecomposition for exact zero readings,
            # this keeps the documented t=0 behavior exact.
            if pressure_gradient == 0.0 or time == 0.0:
                output[index] = 0.0
                continue

            value = 0.0
            for ids, rates, vectors, forcing in spectrum(
                float(viscosity), bx, by
            ):
                amplitude = vectors @ (_integral_factor(rates, time) * forcing)
                value += observation[ids] @ amplitude
            output[index] = pressure_gradient / DENSITY * value
        return output

    def predict(self, experiments):
        if self.viscosity is None:
            raise RuntimeError("fit must be called before predict")
        return np.asarray(self._predict_with_viscosity(experiments, self.viscosity), dtype=float)
