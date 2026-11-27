"""Forward model for the solute-driven motion of a sphere."""

from functools import lru_cache

import numpy as np
from scipy.integrate import quad, solve_bvp


@lru_cache(maxsize=256)
def response(radius, width, strength, slip):
    """Return the viscosity-independent response for one experiment.

    The requested response is ``response(...) / viscosity``.  Arguments are
    scalar values in the ranges documented by README.md.
    """
    # This exact case avoids solving a BVP whose answer is identically zero.
    if strength == 0:
        return 0.0

    radius = float(radius)
    width = float(width)
    strength = float(strength)
    slip = float(slip)
    outer = radius + width

    # With x=(r-radius)/width and c=exp(-U) psi, the l=1 equation is
    # psi_xx + (2 width/r - U_x) psi_x - 2 width**2 psi/r**2 = 0.
    def equations(x, y):
        r = radius + width * x
        return np.array([
            y[1],
            -(2.0 * width / r + 2.0 * strength * (1.0 - x)) * y[1]
            + 2.0 * width**2 * y[0] / r**2,
        ])

    def boundary(left, right):
        return np.array([
            left[1],
            outer * right[1] / width + 2.0 * right[0] - 3.0 * outer,
        ])

    grid = np.linspace(0.0, 1.0, 129)
    r = radius + width * grid
    # Exact solution for zero potential is an effective initial guess over
    # the whole documented parameter range.
    initial = np.array([
        r + radius**3 / (2.0 * r**2),
        width * (1.0 - radius**3 / r**3),
    ])
    solution = solve_bvp(
        equations, boundary, grid, initial, tol=2e-10, max_nodes=10000
    )
    if not solution.success:
        raise RuntimeError(solution.message)

    # For a unit translating sphere with Navier slip, drag/(6*pi*eta*a) is
    # drag_ratio and the radial reciprocal flow is
    # q*a/r + (1-q)*a**3/r**3, where q=3*drag_ratio/2.  The reciprocal
    # theorem contributes the direct-force factor 1-u_r/(cos(theta)).
    beta = slip / radius
    drag_ratio = (1.0 + 2.0 * beta) / (1.0 + 3.0 * beta)
    q = 1.5 * drag_ratio

    def integrand(r_value):
        x = (r_value - radius) / width
        psi = solution.sol(x)[0]
        concentration = np.exp(-strength * (1.0 - x) ** 2) * psi
        dU_dr = -2.0 * strength * (1.0 - x) / width
        reciprocal_factor = (
            r_value**2
            - q * radius * r_value
            - (1.0 - q) * radius**3 / r_value
        )
        return reciprocal_factor * concentration * dU_dr

    integral = quad(
        integrand, radius, outer, epsabs=2e-11, epsrel=2e-11
    )[0]
    return 2.0 * integral / (9.0 * radius * drag_ratio)


def predict_at(experiments, viscosity):
    """Evaluate experiments at a specified viscosity."""
    if viscosity is None or not np.isfinite(viscosity) or viscosity <= 0:
        raise ValueError("fit must be called before predict")
    return np.asarray([
        response(
            experiment["radius"],
            experiment["width"],
            experiment["strength"],
            experiment["slip"],
        )
        for experiment in experiments
    ], dtype=float) / viscosity


class Model:
    def __init__(self):
        self.viscosity = None

    def fit(self, records):
        """Fit and store the uniform solvent viscosity, then return self."""
        # Materialize once so one-shot iterables work as calibration input.
        records = list(records)
        if not records:
            raise ValueError("at least one calibration record is required")

        geometric = np.asarray([
            response(
                record["input"]["radius"],
                record["input"]["width"],
                record["input"]["strength"],
                record["input"]["slip"],
            )
            for record in records
        ], dtype=float)
        values = np.asarray([record["value"] for record in records], dtype=float)
        sigma = np.asarray([record["sigma"] for record in records], dtype=float)
        if (not np.isfinite(values).all() or not np.isfinite(sigma).all()
                or np.any(sigma <= 0)):
            raise ValueError("calibration values and uncertainties must be finite")

        # y = alpha * H, with alpha=1/viscosity.  Scale before multiplying to
        # avoid needless overflow for very small uncertainties.
        scaled_geometry = geometric / sigma
        scaled_values = values / sigma
        denominator = np.dot(scaled_geometry, scaled_geometry)
        if denominator == 0:
            raise ValueError("calibration records contain no response signal")
        alpha = np.dot(scaled_geometry, scaled_values) / denominator

        # Constrain the fitted reciprocal viscosity to the stated range.
        alpha = np.clip(alpha, 1.0 / 1.6, 1.0 / 0.8)
        self.viscosity = 1.0 / alpha
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.viscosity)
