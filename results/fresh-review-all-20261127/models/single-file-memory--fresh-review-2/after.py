"""Prediction model for the tagged particle in an infinite single file.

The long-time covariance of the tagged particle is

    C(t, s) = sqrt(D / (2*pi)) / rho
             * (sqrt(t) + sqrt(s) - sqrt(abs(t-s))).

The dependence on the unknown diffusivity is linear in ``sqrt(D)``, which
makes calibration a one-parameter weighted least-squares problem.
"""

from __future__ import annotations

import numpy as np


_MIN_DIFFUSIVITY = 0.8
_MAX_DIFFUSIVITY = 1.2


def _covariance_factor(density: float, time_a: float, time_b: float) -> float:
    """Return the coefficient multiplying ``sqrt(diffusivity)``."""
    density = float(density)
    time_a = float(time_a)
    time_b = float(time_b)

    if not np.isfinite(density) or density <= 0.0:
        raise ValueError("density must be a positive finite number")
    if (
        not np.isfinite(time_a)
        or not np.isfinite(time_b)
        or time_a <= 0.0
        or time_b <= 0.0
    ):
        raise ValueError("times must be positive finite numbers")

    factor = (
        np.sqrt(time_a)
        + np.sqrt(time_b)
        - np.sqrt(abs(time_a - time_b))
    ) / (density * np.sqrt(2.0 * np.pi))
    if not np.isfinite(factor) or factor < 0.0:
        raise ValueError("covariance coefficient is not finite")
    return float(factor)


def covariance(diffusivity, density, time_a, time_b):
    """Return the limiting tagged-particle covariance coefficient.

    ``time_a`` and ``time_b`` are fixed multipliers in the simultaneous
    long-time scaling; this is not a finite-time simulation.
    """
    diffusivity = float(diffusivity)
    if not np.isfinite(diffusivity) or diffusivity < 0.0:
        raise ValueError("diffusivity must be a non-negative finite number")
    return float(np.sqrt(diffusivity) * _covariance_factor(density, time_a, time_b))


def predict_at(experiments, diffusivity):
    """Evaluate covariance in input order as a one-dimensional array."""
    diffusivity = float(diffusivity)
    if not np.isfinite(diffusivity) or diffusivity < 0.0:
        raise ValueError("diffusivity must be a non-negative finite number")

    # A list comprehension supports mappings, generators, and other
    # iterables while retaining their documented order.
    result = np.asarray(
        [
            covariance(
                diffusivity,
                experiment["density"],
                experiment["time_a"],
                experiment["time_b"],
            )
            for experiment in experiments
        ],
        dtype=float,
    )
    if result.ndim != 1 or not np.isfinite(result).all():
        raise ValueError("predictions must be finite and one-dimensional")
    return result


class Model:
    def __init__(self):
        self.diffusivity = None

    def fit(self, records):
        """Fit the shared diffusivity from calibration records.

        For record ``i``, write ``y_i = a_i q + error_i`` where
        ``q = sqrt(D)`` and ``a_i`` is the known covariance factor.  The
        weighted least-squares estimate is projected onto the physical
        interval ``sqrt(0.8) <= q <= sqrt(1.2)``.
        """
        design = []
        values = []
        sigmas = []

        for record in records:
            inputs = record["input"]
            design.append(
                _covariance_factor(
                    inputs["density"], inputs["time_a"], inputs["time_b"]
                )
            )

            value = float(record["value"])
            sigma = float(record["sigma"])
            if not np.isfinite(value):
                raise ValueError("calibration values must be finite")
            if not np.isfinite(sigma) or sigma <= 0.0:
                raise ValueError("sigma must be a positive finite number")
            values.append(value)
            sigmas.append(sigma)

        if not design:
            raise ValueError("at least one calibration record is required")

        design = np.asarray(design, dtype=float)
        values = np.asarray(values, dtype=float)
        sigmas = np.asarray(sigmas, dtype=float)

        # Form relative weights directly, avoiding overflow in 1/sigma**2
        # when callers provide unusually small (but valid) sigmas.
        smallest_sigma = float(np.min(sigmas))
        scaled_weights = np.square(smallest_sigma / sigmas)
        denominator = np.sum(scaled_weights * np.square(design))
        if not np.isfinite(denominator) or denominator <= 0.0:
            raise ValueError("calibration records do not identify diffusivity")

        q_hat = np.sum(scaled_weights * design * values) / denominator
        if not np.isfinite(q_hat):
            raise ValueError("calibration fit is not finite")

        q_hat = np.clip(
            q_hat, np.sqrt(_MIN_DIFFUSIVITY), np.sqrt(_MAX_DIFFUSIVITY)
        )
        self.diffusivity = float(q_hat * q_hat)
        return self

    def predict(self, experiments):
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        return predict_at(experiments, self.diffusivity)
