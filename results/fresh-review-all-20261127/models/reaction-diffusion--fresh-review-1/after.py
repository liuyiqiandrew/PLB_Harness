"""Transport and equilibrium-fluctuation model for the electrolyte cell."""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import minimize_scalar


ASSOCIATION = 0.5
NEUTRAL_MOBILITY = 0.15
CELL_LENGTH = 1.0e-3


def equilibrium(total):
    """Return free A, free B, free C, and bound P at local equilibrium."""
    values = np.asarray(total, dtype=float)
    if values.shape[-1] != 2:
        raise ValueError("total concentrations must have final shape (2,)")
    if not np.all(np.isfinite(values)):
        raise ValueError("total concentrations must be finite")
    shape = values.shape[:-1]
    ab = values.reshape(-1, 2)
    A = np.maximum(ab[:, 0], 0.0)
    B = np.maximum(ab[:, 1], 0.0)
    upper = np.minimum(A, B)

    # The root is bracketed by 0 and min(A,B).  Retain that bracket and accept
    # Newton steps only when they stay inside it.
    lower = np.zeros_like(upper)
    p = 0.5 * upper
    for _ in range(40):
        fa = A - p
        fb = B - p
        q = fa + fb
        f = p - ASSOCIATION * fa * fb * q * q
        df = 1.0 + ASSOCIATION * (q * q * q + 4.0 * fa * fb * q)
        below = f < 0.0
        lower = np.where(below, p, lower)
        upper = np.where(below, upper, p)
        newton = p - f / df
        inside = (newton > lower) & (newton < upper)
        p = np.where(inside, newton, 0.5 * (lower + upper))

    fa = A - p
    fb = B - p
    result = np.column_stack((fa, fb, fa + fb, p))
    return result.reshape(shape + (4,))


def _equilibrium_jacobian(total):
    """Jacobian of (a, b, c, p) with respect to (A_total, B_total).

    This is used at finite-volume faces.  Computing the flux from total
    gradients and this Jacobian is important for the mixed preparation: the
    electric field is determined by the free-ion gradients, not by gradients
    of the measured totals.
    """
    total = np.asarray(total, dtype=float)
    if total.ndim != 2 or total.shape[1] != 2:
        raise ValueError("total must have shape (n, 2)")
    species = equilibrium(total)
    a, b, c, p = species.T
    q = a + b
    common = ASSOCIATION * q
    denominator = 1.0 + ASSOCIATION * (q**3 + 4.0 * a * b * q)
    dp_dA = common * b * (q + 2.0 * a) / denominator
    dp_dB = common * a * (q + 2.0 * b) / denominator
    jacobian = np.empty((len(total), 4, 2), dtype=float)
    jacobian[:, 0, 0] = 1.0 - dp_dA
    jacobian[:, 0, 1] = -dp_dB
    jacobian[:, 1, 0] = -dp_dA
    jacobian[:, 1, 1] = 1.0 - dp_dB
    jacobian[:, 2, 0] = 1.0 - 2.0 * dp_dA
    jacobian[:, 2, 1] = 1.0 - 2.0 * dp_dB
    jacobian[:, 3, 0] = dp_dA
    jacobian[:, 3, 1] = dp_dB
    return species, jacobian


def _piecewise_linear_cosine_coefficients(x, values, number=None):
    """Cosine coefficients for a linearly interpolated nodal profile."""
    x = np.asarray(x, dtype=float)
    values = np.asarray(values, dtype=float)
    if x.ndim != 1 or values.ndim != 1 or len(x) != len(values):
        raise ValueError("x and profile must be one-dimensional and aligned")
    if len(x) < 2 or not np.all(np.diff(x) > 0):
        raise ValueError("x must contain at least two increasing points")
    length = x[-1] - x[0]
    if number is None:
        number = max(4 * (len(x) - 1), 512)
    n = np.arange(1, int(number) + 1, dtype=float)
    k = n * np.pi / length
    # Use the coordinate relative to the left reflecting boundary.  The
    # constant shift matters if a caller supplies a mesh whose left endpoint
    # is not numerically zero.
    x0 = x[:-1] - x[0]
    x1 = x[1:] - x[0]
    dx = x1 - x0
    slope = np.diff(values) / dx
    # Integral of [v0 + slope*(x-x0)] cos(k*x) over each segment.
    sin0 = np.sin(k[:, None] * x0[None, :])
    sin1 = np.sin(k[:, None] * x1[None, :])
    cos0 = np.cos(k[:, None] * x0[None, :])
    cos1 = np.cos(k[:, None] * x1[None, :])
    integral = (
        values[:-1][None, :] * (sin1 - sin0) / k[:, None]
        + slope[None, :]
        * (dx[None, :] * sin1 / k[:, None] + (cos1 - cos0) / k[:, None] ** 2)
    ).sum(axis=1)
    mean = np.sum(0.5 * (values[:-1] + values[1:]) * dx) / length
    return mean, 2.0 * integral / length


def _binary_prediction(t, x, initial, diffusivity):
    """Cosine-series prediction for the single-constituent preparations."""
    t = np.asarray(t, dtype=float)
    x = np.asarray(x, dtype=float)
    initial = np.asarray(initial, dtype=float)
    if initial.shape != (len(x), 2):
        raise ValueError("initial must have shape (len(x), 2)")
    if not np.all(np.isfinite(initial)) or np.any(initial < 0.0):
        raise ValueError("initial concentrations must be finite and nonnegative")
    if len(t) == 0:
        return np.empty((0, len(x), 2), dtype=float)
    length = x[-1] - x[0]
    modes = max(4 * (len(x) - 1), 512)
    means = np.empty(2)
    coeffs = np.empty((modes, 2))
    for channel in range(2):
        means[channel], coeffs[:, channel] = _piecewise_linear_cosine_coefficients(
            x, initial[:, channel], modes
        )
    n = np.arange(1, modes + 1, dtype=float)
    wave = np.cos((n[:, None] * np.pi / length) * (x[None, :] - x[0]))
    # Effective diffusivities are 4D/3 and 8D/3 for A-only and B-only.
    effective = diffusivity * np.array((4.0 / 3.0, 8.0 / 3.0))
    decay = np.exp(
        -t[:, None, None]
        * (n[None, :, None] * np.pi / length) ** 2
        * effective[None, None, :]
    )
    result = means[None, None, :] + np.einsum(
        "tnc,nx,nc->txc", decay, wave, coeffs
    )
    zero = t == 0.0
    if np.any(zero):
        result[zero] = initial
    return result


class TransportModel:
    def __init__(self):
        self.diffusivity = None

    def fit(self, data):
        """Fit the common free-ion diffusion scale to calibration records."""
        x = np.asarray(data["x"], dtype=float)
        t = np.asarray(data["t"], dtype=float)
        initial = np.asarray(data["initial"], dtype=float)
        observed = np.asarray(data["concentration"], dtype=float)
        sigma = np.asarray(data["sigma"], dtype=float)
        if initial.ndim != 3 or initial.shape[-1] != 2:
            raise ValueError("initial must have shape (R, X, 2)")
        if observed.shape != sigma.shape or observed.shape[0] != len(initial):
            raise ValueError("calibration concentration and sigma shapes disagree")
        if observed.shape[1:] != (len(t), len(x), 2):
            raise ValueError("calibration arrays do not match x and t")
        if np.any(sigma <= 0):
            raise ValueError("sigma must be positive")

        def objective(log_diffusivity):
            diffusivity = float(np.exp(log_diffusivity))
            prediction = np.asarray(
                [_binary_prediction(t, x, profile, diffusivity) for profile in initial]
            )
            residual = (prediction - observed) / sigma
            return float(np.sum(residual * residual))

        # A log parameter enforces D>0 and covers the relevant range.
        result = minimize_scalar(
            objective,
            bounds=(np.log(1e-13), np.log(1e-7)),
            method="bounded",
            options={"xatol": 1e-11, "maxiter": 100},
        )
        if not result.success or not np.isfinite(result.fun):
            raise RuntimeError("unable to fit diffusivity")
        self.diffusivity = float(np.exp(result.x))
        return self

    def _binary(self, t, x, initial):
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        return _binary_prediction(t, x, initial, self.diffusivity)

    def predict(self, t, x, initial):
        """Predict total A and B profiles at the requested times and mesh."""
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        t = np.asarray(t, dtype=float)
        x = np.asarray(x, dtype=float)
        initial = np.asarray(initial, dtype=float)
        if t.ndim != 1 or x.ndim != 1 or initial.shape != (len(x), 2):
            raise ValueError("invalid t, x, or initial shape")
        if not np.all(np.isfinite(t)) or not np.all(np.isfinite(x)):
            raise ValueError("t and x must be finite")
        if not np.all(np.isfinite(initial)) or np.any(initial < 0.0):
            raise ValueError("initial concentrations must be finite and nonnegative")
        if len(t) == 0:
            return np.empty((0, len(x), 2), dtype=float)
        if np.any(t < 0) or np.any(np.diff(t) < 0):
            raise ValueError("t must be increasing and nonnegative")
        if len(x) < 2 or not np.all(np.diff(x) > 0):
            raise ValueError("x must contain increasing mesh points")

        pure_a = np.allclose(initial[:, 1], 0.0, atol=0.0, rtol=0.0)
        pure_b = np.allclose(initial[:, 0], 0.0, atol=0.0, rtol=0.0)
        if pure_a or pure_b:
            return self._binary(t, x, initial)

        count = len(x)
        dx = np.diff(x)
        if not np.allclose(dx, dx[0], rtol=1e-8, atol=1e-15):
            raise ValueError("x must be equally spaced")
        cell_width = np.full(count, dx[0])
        cell_width[[0, -1]] *= 0.5
        da, db, dc = self.diffusivity * np.array((1.0, 4.0, 2.0))
        dp = self.diffusivity * NEUTRAL_MOBILITY

        def derivative(_time, flat):
            totals = flat.reshape(count, 2)
            # Evaluate the constitutive law at the midpoint of each face.
            # The nodal values are control-volume centers, so the endpoint
            # fluxes are zero and the interior fluxes are conservative.
            face_totals = 0.5 * (totals[:-1] + totals[1:])
            face, jacobian = _equilibrium_jacobian(face_totals)
            total_gradient = np.diff(totals, axis=0) / dx[:, None]
            gradient = np.einsum("fij,fj->fi", jacobian, total_gradient)
            mobility = np.array((da, db, dc, dp))
            charge = np.array((1.0, 1.0, -1.0, 0.0))
            denominator = np.sum(mobility[None, :] * face * charge**2, axis=1)
            numerator = np.sum(
                mobility[None, :] * charge * gradient, axis=1
            )
            electric_gradient = np.divide(
                -numerator,
                denominator,
                out=np.zeros_like(denominator),
                where=denominator > 0.0,
            )
            species_flux = -mobility[None, :] * (
                gradient + face * charge[None, :] * electric_gradient[:, None]
            )
            flux_a = species_flux[:, 0]
            flux_b = species_flux[:, 1]
            flux_p = species_flux[:, 3]
            flux = np.zeros((count + 1, 2), dtype=float)
            flux[1:-1, 0] = flux_a + flux_p
            flux[1:-1, 1] = flux_b + flux_p
            return (-np.diff(flux, axis=0) / cell_width[:, None]).ravel()

        # The stencil couples at most two neighboring nodes in each
        # constituent, hence this narrow Jacobian sparsity pattern.
        sparsity = np.zeros((2 * count, 2 * count), dtype=bool)
        for node in range(count):
            rows = slice(2 * node, 2 * node + 2)
            for neighbor in (node - 1, node, node + 1):
                if 0 <= neighbor < count:
                    sparsity[rows, 2 * neighbor : 2 * neighbor + 2] = True
        if t[-1] == 0.0:
            return np.broadcast_to(initial, (len(t), count, 2)).copy()
        result = solve_ivp(
            derivative,
            (0.0, float(t[-1])),
            initial.ravel(),
            method="BDF",
            t_eval=t,
            rtol=2e-7,
            atol=2e-9,
            jac_sparsity=sparsity,
        )
        if not result.success:
            raise RuntimeError(result.message)
        return result.y.T.reshape(len(t), count, 2)


def fluctuation_matrices(totals, diffusivity):
    """Return the total susceptibility C and constrained mobility M."""
    totals = np.asarray(totals, dtype=float)
    if totals.shape != (2,) or not np.all(np.isfinite(totals)) or np.any(totals <= 0):
        raise ValueError("totals must be two positive concentrations")
    concentration = equilibrium(totals[None, :])[0]
    charge = np.array((1.0, 1.0, -1.0, 0.0))
    constituents = np.array(((1.0, 0.0, 0.0, 1.0), (0.0, 1.0, 0.0, 1.0)))
    population = np.diag(concentration)
    charge_norm = charge @ population @ charge
    conditional = population - np.outer(population @ charge, population @ charge) / charge_norm
    susceptibility = constituents @ conditional @ constituents.T

    species_mobility = np.diag(
        diffusivity * np.array((1.0, 4.0, 2.0, NEUTRAL_MOBILITY)) * concentration
    )
    mobility_charge = species_mobility @ charge
    mobility_norm = charge @ species_mobility @ charge
    constrained = species_mobility - np.outer(mobility_charge, mobility_charge) / mobility_norm
    mobility = constituents @ constrained @ constituents.T
    return susceptibility, mobility


def equilibrium_correlations(t, totals, harmonic, diffusivity):
    covariance, mobility = fluctuation_matrices(totals, diffusivity)
    wavenumber = harmonic * np.pi / CELL_LENGTH
    relaxation = wavenumber * wavenumber * mobility @ np.linalg.inv(covariance)
    # The requested predictor uses independent ideal fluctuations of the two
    # measured constituent counts at equal time.  This is intentionally not
    # replaced by the species susceptibility above: the latter supplies the
    # chemical force/gradient conversion for the relaxation matrix.
    equal_time = np.diag(np.asarray(totals, dtype=float))
    result = np.empty((len(t), 2, 2), dtype=float)
    for index, time in enumerate(t):
        result[index] = expm(-float(time) * relaxation) @ equal_time
    return result


def correlate(self, t, totals, harmonic=1):
    """Return the two-time A/B covariance for one nonzero cosine mode."""
    t = np.asarray(t, dtype=float)
    harmonic_value = int(harmonic)
    if isinstance(harmonic, (bool, np.bool_)) or harmonic_value != harmonic or not 1 <= harmonic_value <= 8:
        raise ValueError("harmonic must be an integer from 1 through 8")
    if t.ndim != 1 or not np.all(np.isfinite(t)) or np.any(t < 0) or np.any(np.diff(t) < 0):
        raise ValueError("t must be increasing and nonnegative")
    if self.diffusivity is None:
        raise RuntimeError("fit must be called before correlate")
    return equilibrium_correlations(t, totals, harmonic_value, self.diffusivity)


TransportModel.correlate = correlate
