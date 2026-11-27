"""Reduced transport model for the rapidly associating electrolyte.

The state evolved by the mean-transport solver is the pair of conserved
constituents ``(A, B)``.  The four species are reconstructed locally from
chemical equilibrium and electroneutrality.
"""

import numpy as np
from scipy.fft import dct, idct
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import minimize_scalar
from scipy.sparse import diags


# A+ + B+ + 2 C- <-> P
ASSOCIATION = 0.5
NEUTRAL_MOBILITY = 0.15
CELL_LENGTH = 1.0e-3


def equilibrium(total):
    """Return equilibrated free species and cluster concentrations.

    ``total[..., 0]`` and ``total[..., 1]`` are the conserved A and B
    concentrations.  The scalar equation for the cluster concentration is
    monotone on its physical interval, so bisection gives a robust solve,
    including at points where one constituent is absent.

    The returned last axis is ``(a, b, c, p)``.
    """
    values = np.asarray(total, dtype=float)
    if values.ndim == 0 or values.shape[-1] != 2:
        raise ValueError("total must have a final dimension of length 2")
    if not np.all(np.isfinite(values)):
        raise ValueError("total concentrations must be finite")
    a_total = values[..., 0]
    b_total = values[..., 1]

    if np.any(a_total < 0) or np.any(b_total < 0):
        raise ValueError("total concentrations must be nonnegative")

    lower = np.zeros_like(a_total)
    upper = np.minimum(a_total, b_total)

    # f(p) = p - K (A-p)(B-p)(A+B-2p)^2 is strictly increasing on the
    # physical interval.  Sixty-four steps are more than enough at the
    # concentration scale used here and avoid Newton overshoots.
    for _ in range(64):
        middle = 0.5 * (lower + upper)
        free_a = a_total - middle
        free_b = b_total - middle
        anion = free_a + free_b
        function = middle - ASSOCIATION * free_a * free_b * anion**2
        positive = function > 0
        upper = np.where(positive, middle, upper)
        lower = np.where(positive, lower, middle)

    bound = 0.5 * (lower + upper)
    free_a = a_total - bound
    free_b = b_total - bound
    anion = free_a + free_b
    return np.stack((free_a, free_b, anion, bound), axis=-1)


def _neumann_eigenvalues(x):
    """Discrete Neumann eigenvalues for an equally spaced node mesh."""
    mesh = np.asarray(x, dtype=float)
    if mesh.ndim != 1 or mesh.size < 2:
        raise ValueError("x must contain at least two mesh points")
    if not np.all(np.isfinite(mesh)):
        raise ValueError("x must contain finite mesh points")
    spacing = np.diff(mesh)
    if not np.allclose(spacing, spacing[0], rtol=1e-10, atol=1e-15):
        raise ValueError("x must be equally spaced")
    if spacing[0] <= 0:
        raise ValueError("x must be strictly increasing")
    n = mesh.size
    mode = np.arange(n, dtype=float)
    return 4.0 / spacing[0] ** 2 * np.sin(mode * np.pi / (2.0 * (n - 1))) ** 2


def _binary_solution(t, x, initial, diffusivity):
    """Exact discrete Neumann-mode solution for a one-cation preparation."""
    times = np.asarray(t, dtype=float)
    mesh = np.asarray(x, dtype=float)
    values = np.asarray(initial, dtype=float)
    if values.shape != (mesh.size, 2):
        raise ValueError("initial must have shape (len(x), 2)")
    if times.ndim != 1 or not np.all(np.isfinite(times)):
        raise ValueError("t must be a finite one-dimensional array")
    if np.any(times < 0) or np.any(np.diff(times) < 0):
        raise ValueError("t must be increasing and nonnegative")
    if not np.all(np.isfinite(values)) or np.any(values < 0):
        raise ValueError("initial concentrations must be finite and nonnegative")
    if times.size == 0:
        return np.empty((0, mesh.size, 2), dtype=float)

    eigenvalues = _neumann_eigenvalues(mesh)
    coefficients = dct(values, type=1, axis=0)
    ambipolar_factors = np.array([4.0 / 3.0, 8.0 / 3.0])
    rates = eigenvalues[:, None] * float(diffusivity) * ambipolar_factors[None, :]
    evolved = np.exp(-times[:, None, None] * rates[None, :, :])
    return idct(evolved * coefficients[None, :, :], type=1, axis=1)


class TransportModel:
    def __init__(self):
        self.diffusivity = None

    def fit(self, data):
        """Fit the common ionic diffusion scale to the calibration records."""
        initial = np.asarray(data["initial"], dtype=float)
        observed = np.asarray(data["concentration"], dtype=float)
        sigma = np.asarray(data["sigma"], dtype=float)
        times = np.asarray(data["t"], dtype=float)
        mesh = np.asarray(data["x"], dtype=float)

        if initial.ndim != 3 or initial.shape[-1] != 2:
            raise ValueError("initial must have shape (preparations, x, 2)")
        if not np.all(np.isfinite(initial)) or np.any(initial < 0):
            raise ValueError("initial concentrations must be finite and nonnegative")
        if observed.shape != (initial.shape[0], times.size, mesh.size, 2):
            raise ValueError("calibration concentration has an incompatible shape")
        if (sigma.shape != observed.shape or not np.all(np.isfinite(sigma))
                or np.any(sigma <= 0)):
            raise ValueError("sigma must be finite, positive and match concentration")
        if not np.all(np.isfinite(observed)):
            raise ValueError("concentration must be finite")
        if (times.ndim != 1 or times.size == 0
                or not np.all(np.isfinite(times)) or np.any(times < 0)):
            raise ValueError("t must be a nonempty finite array of nonnegative times")
        if np.any(np.diff(times) < 0):
            raise ValueError("t must be increasing")
        if initial.shape[1] != mesh.size:
            raise ValueError("initial and x have incompatible shapes")

        eigenvalues = _neumann_eigenvalues(mesh)
        coefficients = dct(initial, type=1, axis=1)
        factors = np.array([4.0 / 3.0, 8.0 / 3.0])

        def weighted_error(log_diffusivity):
            diffusivity = np.exp(float(log_diffusivity))
            rates = eigenvalues[None, :, None] * diffusivity * factors[None, None, :]
            decay = np.exp(-times[None, :, None, None] * rates[:, None, :, :])
            prediction = idct(
                decay * coefficients[:, None, :, :], type=1, axis=2
            )
            residual = (prediction - observed) / sigma
            return float(np.sum(residual * residual))

        # The logarithmic parameterization enforces D>0.  The wide bracket is
        # deliberately expressed in logarithmic coordinates so the fit does
        # not depend on a particular choice of concentration units or on an
        # initial guess.
        result = minimize_scalar(
            weighted_error,
            bounds=(np.log(1e-16), np.log(1e-2)),
            method="bounded",
            options={"xatol": 1e-13, "maxiter": 300},
        )
        if not result.success or not np.isfinite(result.x):
            raise RuntimeError("could not fit diffusivity")
        self.diffusivity = float(np.exp(result.x))
        return self

    def _binary(self, t, x, initial):
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        return _binary_solution(t, x, initial, self.diffusivity)

    def predict(self, t, x, initial):
        """Predict total A and B concentrations on the supplied mesh."""
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        times = np.asarray(t, dtype=float)
        mesh = np.asarray(x, dtype=float)
        values = np.asarray(initial, dtype=float)
        if times.ndim != 1 or not np.all(np.isfinite(times)):
            raise ValueError("t must be a finite one-dimensional array")
        if np.any(times < 0) or np.any(np.diff(times) < 0):
            raise ValueError("t must be increasing and nonnegative")
        if values.shape != (mesh.size, 2):
            raise ValueError("initial must have shape (len(x), 2)")
        if not np.all(np.isfinite(values)) or np.any(values < 0):
            raise ValueError("initial concentrations must be finite and nonnegative")
        _neumann_eigenvalues(mesh)  # validate the mesh before any shortcut
        if times.size == 0:
            return np.empty((0, mesh.size, 2), dtype=float)

        # A single constituent is exactly an ambipolar diffusion problem.
        # This branch is also used by calibration and avoids unnecessary
        # nonlinear time integration.
        if np.all(values[:, 0] == 0) or np.all(values[:, 1] == 0):
            return self._binary(times, mesh, values)

        if times[-1] == 0:
            return values[None, :, :].copy()

        count = mesh.size
        spacing = mesh[1] - mesh[0]
        widths = np.full(count, spacing)
        widths[[0, -1]] *= 0.5
        da, db, dc = self.diffusivity * np.array([1.0, 4.0, 2.0])
        dp = self.diffusivity * NEUTRAL_MOBILITY

        def derivative(_time, flat):
            totals = flat.reshape(count, 2)
            species = equilibrium(totals)
            face_species = 0.5 * (species[:-1] + species[1:])
            gradient = np.diff(species, axis=0) / spacing

            denominator = (
                da * face_species[:, 0]
                + db * face_species[:, 1]
                + dc * face_species[:, 2]
            )
            numerator = (
                -da * gradient[:, 0]
                -db * gradient[:, 1]
                +dc * gradient[:, 2]
            )
            potential_gradient = np.divide(
                numerator,
                denominator,
                out=np.zeros_like(numerator),
                where=denominator > 0,
            )

            free_flux = -np.stack(
                (
                    da * (gradient[:, 0] + face_species[:, 0] * potential_gradient),
                    db * (gradient[:, 1] + face_species[:, 1] * potential_gradient),
                ),
                axis=1,
            )
            bound_flux = -dp * gradient[:, 3]
            constituent_flux = free_flux + bound_flux[:, None]

            flux = np.zeros((count + 1, 2), dtype=float)
            flux[1:-1] = constituent_flux
            return (-np.diff(flux, axis=0) / widths[:, None]).ravel()

        # The stencil couples only nearby node pairs, which makes BDF both
        # stable and efficient for the stiffest mesh modes.
        matrix_size = 2 * count
        sparsity = diags(
            [np.ones(matrix_size - abs(offset)) for offset in range(-3, 4)],
            range(-3, 4),
            shape=(matrix_size, matrix_size),
            format="csr",
        )
        result = solve_ivp(
            derivative,
            (0.0, float(times[-1])),
            values.ravel(),
            method="BDF",
            t_eval=times,
            rtol=2e-8,
            atol=2e-11,
            jac_sparsity=sparsity,
        )
        if not result.success:
            raise RuntimeError(result.message)
        return result.y.T.reshape(times.size, count, 2)


def fluctuation_matrices(totals, diffusivity):
    """Return the constrained susceptibility and mobility matrices."""
    totals = np.asarray(totals, dtype=float)
    if (totals.shape != (2,) or not np.all(np.isfinite(totals))
            or np.any(totals <= 0)):
        raise ValueError("totals must contain two finite positive concentrations")
    if not np.isfinite(diffusivity) or diffusivity <= 0:
        raise ValueError("diffusivity must be finite and positive")
    concentration = equilibrium(totals)
    charge = np.array([1.0, 1.0, -1.0, 0.0])
    constituents = np.array([[1.0, 0.0, 0.0, 1.0], [0.0, 1.0, 0.0, 1.0]])

    population = np.diag(concentration)
    charge_variance = charge @ population @ charge
    conditional = population - np.outer(
        concentration * charge, concentration * charge
    ) / charge_variance
    susceptibility = constituents @ conditional @ constituents.T

    species_diffusivity = float(diffusivity) * np.array([1.0, 4.0, 2.0, 0.15])
    mobility_species = np.diag(species_diffusivity * concentration)
    mobility_charge = mobility_species @ charge
    constrained = mobility_species - np.outer(mobility_charge, mobility_charge) / (
        charge @ mobility_species @ charge
    )
    mobility = constituents @ constrained @ constituents.T
    return susceptibility, mobility


def equilibrium_correlations(t, totals, harmonic, diffusivity):
    """Return the normalized two-time covariance for one cosine mode."""
    times = np.asarray(t, dtype=float)
    if (times.ndim != 1 or not np.all(np.isfinite(times))
            or np.any(times < 0) or np.any(np.diff(times) < 0)):
        raise ValueError("t must be a finite, increasing, nonnegative array")
    if not np.isscalar(harmonic) or int(harmonic) != harmonic:
        raise ValueError("harmonic must be an integer from 1 through 8")
    harmonic = int(harmonic)
    if harmonic < 1 or harmonic > 8:
        raise ValueError("harmonic must be an integer from 1 through 8")
    susceptibility, mobility = fluctuation_matrices(totals, diffusivity)
    wave_number = harmonic * np.pi / CELL_LENGTH
    # The deterministic linearized equation is dT/dt = -q² M S⁻¹ T.
    # Solve rather than explicitly invert S; this is both more accurate and
    # keeps the expression well behaved for strongly associated mixtures.
    relaxation = wave_number**2 * np.linalg.solve(
        susceptibility, mobility.T
    ).T
    equal_time = np.diag(np.asarray(totals, dtype=float))
    if times.size == 0:
        return np.empty((0, 2, 2), dtype=float)
    return np.array([expm(-float(time) * relaxation) @ equal_time for time in times])


def correlate(self, t, totals, harmonic=1):
    """Bound-method implementation retained as a small public convenience."""
    if self.diffusivity is None:
        raise RuntimeError("fit must be called before correlate")
    return equilibrium_correlations(t, totals, harmonic, self.diffusivity)


TransportModel.correlate = correlate
