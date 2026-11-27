"""Transport and equilibrium-fluctuation model for the electrolyte cell."""

import numpy as np
from scipy.fft import dct, idct
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
from scipy.linalg import expm
from scipy.sparse import diags


# A + B + 2 C <-> P, with concentrations in mol/m^3.
ASSOCIATION = 0.5
NEUTRAL_MOBILITY = 0.15
CELL_LENGTH = 1.0e-3


def equilibrium(total):
    """Return equilibrium ``(c_A, c_B, c_C, p)`` for total ``(a, b)``."""
    values = np.asarray(total, dtype=float)
    if values.shape == (2,):
        scalar = True
        original_shape = values.shape
        values = values.reshape(1, 2)
    else:
        scalar = False
        original_shape = values.shape
        if values.ndim < 1 or values.shape[-1] != 2:
            raise ValueError("total must have a final dimension of length 2")
        values = values.reshape(-1, 2)
    if not np.isfinite(values).all():
        raise ValueError("total concentrations must be finite")
    if np.any(values < 0):
        raise ValueError("total concentrations must be nonnegative")

    a, b = values[:, 0], values[:, 1]
    upper = np.minimum(a, b)
    bound = np.zeros_like(a)
    for _ in range(80):
        free_a, free_b = a - bound, b - bound
        anion = free_a + free_b
        function = bound - ASSOCIATION * free_a * free_b * anion**2
        derivative = 1.0 + ASSOCIATION * (
            anion**3 + 4.0 * free_a * free_b * anion
        )
        next_bound = np.clip(bound - function / derivative, 0.0, upper)
        if np.max(np.abs(next_bound - bound), initial=0.0) <= 2e-14:
            bound = next_bound
            break
        bound = next_bound

    result = np.column_stack((a - bound, b - bound, a + b - 2.0 * bound, bound))
    if scalar:
        return result[0]
    return result.reshape(original_shape[:-1] + (4,))


def _neumann_modes(initial, t, diffusivity, x):
    """Exact discrete Neumann evolution for a one-cation preparation."""
    initial = np.asarray(initial, dtype=float)
    t = np.asarray(t, dtype=float)
    x = np.asarray(x, dtype=float)
    npoints = x.size
    dx = x[1] - x[0]
    mode = np.arange(npoints, dtype=float)
    eigenvalue = 4.0 / dx**2 * np.sin(mode * np.pi / (2.0 * (npoints - 1))) ** 2
    coefficients = dct(initial, type=1, axis=0)
    rates = diffusivity * eigenvalue[:, None] * np.asarray([4.0 / 3.0, 8.0 / 3.0])[None, :]
    return idct(
        np.exp(-t[:, None, None] * rates[None, :, :]) * coefficients[None, :, :],
        type=1,
        axis=1,
    )


class TransportModel:
    def __init__(self):
        self.diffusivity = None

    def fit(self, data):
        """Fit and store the positive common diffusion scale from calibration."""
        x = np.asarray(data["x"], dtype=float)
        times = np.asarray(data["t"], dtype=float)
        initial = np.asarray(data["initial"], dtype=float)
        observed = np.asarray(data["concentration"], dtype=float)
        sigma = np.asarray(data["sigma"], dtype=float)
        if x.ndim != 1 or x.size < 2 or not np.isfinite(x).all():
            raise ValueError("x must be a finite one-dimensional mesh")
        if np.any(np.diff(x) <= 0) or not np.allclose(np.diff(x), np.diff(x)[0]):
            raise ValueError("x must be an equally spaced increasing mesh")
        if times.ndim != 1 or times.size == 0 or np.any(~np.isfinite(times)):
            raise ValueError("t must be a finite nonempty one-dimensional array")
        if np.any(np.diff(times) < 0) or times[0] < 0:
            raise ValueError("t must be increasing and nonnegative")
        if initial.ndim != 3 or initial.shape[-2:] != (x.size, 2):
            raise ValueError("initial has an incompatible shape")
        if not np.isfinite(initial).all() or np.any(initial < 0):
            raise ValueError("initial concentrations must be finite and nonnegative")
        expected = (initial.shape[0], times.size, x.size, 2)
        if observed.shape != expected or sigma.shape != expected:
            raise ValueError("calibration arrays have incompatible shapes")
        if not np.isfinite(observed).all():
            raise ValueError("calibration concentrations must be finite")
        if np.any(sigma <= 0) or not np.isfinite(sigma).all():
            raise ValueError("sigma must be finite and positive")

        def objective(log10_diffusivity):
            diffusivity = 10.0 ** float(log10_diffusivity)
            value = 0.0
            for preparation in range(initial.shape[0]):
                prediction = _neumann_modes(initial[preparation], times, diffusivity, x)
                residual = (prediction - observed[preparation]) / sigma[preparation]
                value += float(np.sum(residual * residual))
            return value

        result = minimize_scalar(
            objective,
            bounds=(-13.0, -7.0),
            method="bounded",
            options={"xatol": 1e-11, "maxiter": 200},
        )
        if not result.success or not np.isfinite(result.fun):
            raise RuntimeError("unable to fit diffusivity")
        self.diffusivity = float(10.0 ** result.x)
        return self

    def _binary(self, t, x, initial):
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        return _neumann_modes(initial, t, self.diffusivity, x)

    def predict(self, t, x, initial):
        """Predict total A and B concentrations at the requested times."""
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        t = np.asarray(t, dtype=float)
        x = np.asarray(x, dtype=float)
        initial = np.asarray(initial, dtype=float)
        if t.ndim != 1 or np.any(~np.isfinite(t)) or np.any(t < 0):
            raise ValueError("t must be a finite nonnegative one-dimensional array")
        if t.size and np.any(np.diff(t) < 0):
            raise ValueError("t must be increasing")
        if x.ndim != 1 or x.size < 2 or np.any(~np.isfinite(x)):
            raise ValueError("x must be a finite mesh with at least two points")
        spacing = np.diff(x)
        if np.any(spacing <= 0) or not np.allclose(spacing, spacing[0], rtol=2e-10, atol=1e-15):
            raise ValueError("x must be an equally spaced increasing mesh")
        if initial.shape != (x.size, 2) or not np.isfinite(initial).all():
            raise ValueError("initial must have shape (len(x), 2) and be finite")
        if np.any(initial < 0):
            raise ValueError("initial concentrations must be nonnegative")
        if t.size == 0:
            return np.empty((0, x.size, 2), dtype=float)
        if t[-1] == 0.0:
            return np.repeat(initial[None, :, :], t.size, axis=0)
        if np.all(initial[:, 0] == 0.0) or np.all(initial[:, 1] == 0.0):
            return self._binary(t, x, initial)

        npoints = x.size
        dx = spacing[0]
        da, db, dc = self.diffusivity * np.asarray([1.0, 4.0, 2.0])
        dp = self.diffusivity * NEUTRAL_MOBILITY
        volumes = np.full(npoints, dx)
        volumes[[0, -1]] = dx / 2.0

        def derivative(_time, flat_state):
            totals = flat_state.reshape(npoints, 2)
            # BDF may evaluate its finite-difference Jacobian at an
            # infinitesimally negative trial value next to a zero
            # concentration.  Such a trial is numerical rather than a
            # physical state; use the limiting nonnegative equilibrium closure
            # for that evaluation.
            species = equilibrium(np.maximum(totals, 0.0))
            face_species = 0.5 * (species[:-1] + species[1:])
            gradient = np.diff(species, axis=0) / dx
            denominator = (
                da * face_species[:, 0]
                + db * face_species[:, 1]
                + dc * face_species[:, 2]
            )
            numerator = da * gradient[:, 0] + db * gradient[:, 1] - dc * gradient[:, 2]
            field_gradient = np.divide(
                -numerator, denominator,
                out=np.zeros_like(numerator), where=denominator > 0,
            )
            flux_a = -da * (gradient[:, 0] + face_species[:, 0] * field_gradient)
            flux_b = -db * (gradient[:, 1] + face_species[:, 1] * field_gradient)
            flux_p = -dp * gradient[:, 3]
            face_flux = np.column_stack((flux_a + flux_p, flux_b + flux_p))
            flux = np.zeros((npoints + 1, 2), dtype=float)
            flux[1:-1] = face_flux
            return (-np.diff(flux, axis=0) / volumes[:, None]).ravel()

        sparsity = diags(
            [np.ones(2 * npoints - abs(offset)) for offset in range(-3, 4)],
            range(-3, 4), shape=(2 * npoints, 2 * npoints), format="csr",
        )
        # scipy requires strictly increasing t_eval values.  The public
        # interface permits an increasing array with repeated samples, so
        # integrate only at the unique times and restore the requested order.
        integration_times, inverse = np.unique(t, return_inverse=True)
        result = solve_ivp(
            derivative, (0.0, float(integration_times[-1])), initial.ravel(),
            method="BDF", t_eval=integration_times, rtol=2e-7, atol=2e-10,
            jac_sparsity=sparsity,
        )
        if not result.success:
            raise RuntimeError(result.message)
        prediction = result.y.T.reshape(integration_times.size, npoints, 2)
        prediction = prediction[inverse]
        prediction[t == 0.0] = initial
        return prediction

    def correlate(self, t, totals, harmonic=1):
        """Return the detector-normalized equilibrium mode covariance."""
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before correlate")
        return equilibrium_correlations(t, totals, harmonic, self.diffusivity)


def fluctuation_matrices(totals, diffusivity):
    """Return the charge-conditioned susceptibility and mobility matrices."""
    concentration = equilibrium(np.asarray(totals, dtype=float))
    charge = np.asarray([1.0, 1.0, -1.0, 0.0])
    constituents = np.asarray([[1.0, 0.0, 0.0, 1.0], [0.0, 1.0, 0.0, 1.0]])
    species_covariance = np.diag(concentration)
    charge_variance = charge @ species_covariance @ charge
    conditioned = species_covariance - np.outer(
        species_covariance @ charge, species_covariance @ charge
    ) / charge_variance
    susceptibility = constituents @ conditioned @ constituents.T
    species_mobility = np.diag(
        diffusivity * np.asarray([1.0, 4.0, 2.0, NEUTRAL_MOBILITY]) * concentration
    )
    current_vector = species_mobility @ charge
    current_mobility = charge @ species_mobility @ charge
    projected = species_mobility - np.outer(current_vector, current_vector) / current_mobility
    mobility = constituents @ projected @ constituents.T
    return susceptibility, mobility


def equilibrium_correlations(t, totals, harmonic, diffusivity):
    """Calculate the documented detector-normalized mode covariance."""
    t = np.asarray(t, dtype=float)
    if t.ndim != 1 or np.any(~np.isfinite(t)) or np.any(t < 0):
        raise ValueError("t must be a finite nonnegative one-dimensional array")
    if t.size and np.any(np.diff(t) < 0):
        raise ValueError("t must be increasing")
    totals = np.asarray(totals, dtype=float)
    if totals.shape != (2,) or np.any(~np.isfinite(totals)) or np.any(totals <= 0):
        raise ValueError("totals must contain two positive finite concentrations")
    harmonic_array = np.asarray(harmonic)
    if harmonic_array.ndim != 0 or isinstance(harmonic, (bool, np.bool_)):
        raise ValueError("harmonic must be an integer from 1 through 8")
    try:
        harmonic_float = float(harmonic_array)
    except (TypeError, ValueError):
        raise ValueError("harmonic must be an integer from 1 through 8") from None
    if not np.isfinite(harmonic_float):
        raise ValueError("harmonic must be an integer from 1 through 8")
    harmonic_value = int(harmonic_float)
    if harmonic_value != harmonic_float or harmonic_value not in range(1, 9):
        raise ValueError("harmonic must be an integer from 1 through 8")
    harmonic = harmonic_value

    susceptibility, mobility = fluctuation_matrices(totals, diffusivity)
    wave_number = harmonic * np.pi / CELL_LENGTH
    # This is Lambda chi^{-1}, written without explicitly forming chi^{-1}.
    # It is also the linearization of the nonlinear total-concentration
    # transport equation about this uniform equilibrium state.  The detector
    # normalization in the specification supplies independent total-
    # constituent fluctuations at equal time, hence diag(totals), rather than
    # the intermediate species susceptibility used to form the relaxation.
    relaxation = wave_number**2 * np.linalg.solve(
        susceptibility.T, mobility.T
    ).T
    equal_time = np.diag(totals)
    if t.size == 0:
        return np.empty((0, 2, 2), dtype=float)
    return np.asarray([expm(-float(lag) * relaxation) @ equal_time for lag in t])
