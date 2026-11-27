"""Prediction model for the limiting tagged-particle covariance.

The initial file is a deterministic lattice. Consequently, the off-diagonal
covariance is determined by the joint crossing probability of one Brownian
trajectory at the two observation times; it is not the covariance formula for
an equilibrium file with initial number fluctuations.
"""

import numpy as np


_SQRT_2PI = np.sqrt(2.0 * np.pi)
_DIFFUSIVITY_LOWER = 0.8
_DIFFUSIVITY_UPPER = 1.2


def _crossing_integral(correlation):
    """Return the dimensionless bivariate crossing-covariance integral."""
    q = float(correlation)
    if not np.isfinite(q) or q <= 0.0 or q > 1.0:
        raise ValueError("the time correlation must lie in (0, 1]")

    phi0 = 1.0 / _SQRT_2PI
    if q == 1.0:
        # In the equal-time limit the two crossing indicators coincide.
        return 1.0 / (2.0 * np.sqrt(np.pi))

    s = np.sqrt(1.0 - q * q)
    h = np.sqrt(1.0 + q * q)

    # The two terms are the integrals of the joint upper-tail probability and
    # the product of upper-tail probabilities, respectively.
    joint = 0.5 * phi0 * (1.0 + q + (s / q) * (s - 1.0))
    product = 0.5 * phi0 * (
        1.0 - q / h + (1.0 - 1.0 / h) / q
    )
    return joint - product


def covariance(diffusivity, density, time_a, time_b):
    """Compute the requested asymptotic covariance coefficient."""
    d = float(diffusivity)
    rho = float(density)
    ta = float(time_a)
    tb = float(time_b)
    if not (np.isfinite(d) and d >= 0.0):
        raise ValueError("diffusivity must be finite and nonnegative")
    if not (np.isfinite(rho) and rho > 0.0):
        raise ValueError("density must be finite and positive")
    if not (np.isfinite(ta) and np.isfinite(tb) and ta > 0.0 and tb > 0.0):
        raise ValueError("times must be finite and positive")

    t_min = min(ta, tb)
    q = np.sqrt(t_min / max(ta, tb))
    return (2.0 * np.sqrt(2.0 * d * t_min) / rho
            * _crossing_integral(q))


def predict_at(experiments, diffusivity):
    """Predict in the same order as the supplied experiment dictionaries."""
    return np.asarray([
        covariance(diffusivity, e["density"], e["time_a"], e["time_b"])
        for e in experiments
    ], dtype=float)


class Model:
    def __init__(self):
        self.diffusivity = None

    def fit(self, records):
        """Fit the shared diffusivity by weighted least squares.

        Prediction is proportional to ``sqrt(diffusivity)``, so the fit is
        linear in that parameter and then clipped to the physical interval.
        """
        g = []
        values = []
        sigmas = []
        for record in records:
            experiment = record["input"]
            g.append(covariance(
                1.0,
                experiment["density"],
                experiment["time_a"],
                experiment["time_b"],
            ))
            values.append(float(record["value"]))
            sigmas.append(float(record["sigma"]))

        g = np.asarray(g, dtype=float)
        values = np.asarray(values, dtype=float)
        sigmas = np.asarray(sigmas, dtype=float)
        if g.size == 0:
            raise ValueError("at least one calibration record is required")
        if (not np.isfinite(values).all() or
                not np.isfinite(sigmas).all() or
                np.any(sigmas <= 0.0)):
            raise ValueError("calibration values and sigmas must be valid")

        weights = 1.0 / np.square(sigmas)
        a0 = np.sum(weights * g * values) / np.sum(weights * g * g)
        a = np.clip(a0,
                    np.sqrt(_DIFFUSIVITY_LOWER),
                    np.sqrt(_DIFFUSIVITY_UPPER))
        self.diffusivity = float(a * a)
        return self

    def predict(self, experiments):
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        return predict_at(experiments, self.diffusivity)
