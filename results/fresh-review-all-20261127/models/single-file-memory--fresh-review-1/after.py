import numpy as np


# The covariance is linear in u = sqrt(D), which is also the convenient
# parameter in which to perform the calibration fit.
_D_MIN = 0.8
_D_MAX = 1.2


def _shape(density, time_a, time_b):
    """Return the covariance shape with the factor ``sqrt(D)`` removed."""
    density = float(density)
    time_a = float(time_a)
    time_b = float(time_b)

    if not np.isfinite(density) or density <= 0.0:
        raise ValueError("density must be finite and positive")
    if (not np.isfinite(time_a) or not np.isfinite(time_b)
            or time_a <= 0.0 or time_b <= 0.0):
        raise ValueError("times must be finite and positive")

    # This is the sub-fractional Brownian shape: the first term is
    # sqrt(time_a + time_b), rather than sqrt(time_a) + sqrt(time_b).
    return (np.sqrt(time_a + time_b)
            - np.sqrt(abs(time_a - time_b))) / (density * np.sqrt(np.pi))


def covariance(diffusivity, density, time_a, time_b):
    """Return the limiting covariance coefficient for one experiment."""
    diffusivity = float(diffusivity)
    if not np.isfinite(diffusivity) or diffusivity < 0.0:
        raise ValueError("diffusivity must be finite and non-negative")
    return float(np.sqrt(diffusivity) * _shape(density, time_a, time_b))


def predict_at(experiments, diffusivity):
    """Predict experiments in input order as a one-dimensional array."""
    diffusivity = float(diffusivity)
    if not np.isfinite(diffusivity) or diffusivity < 0.0:
        raise ValueError("diffusivity must be finite and non-negative")

    # A list comprehension supports arbitrary iterables, including generators,
    # and gives an array of shape (0,) for an empty iterable.
    return np.asarray([
        covariance(diffusivity, e["density"], e["time_a"], e["time_b"])
        for e in experiments
    ], dtype=float)


class Model:
    def __init__(self):
        self.diffusivity = None

    def fit(self, records):
        """Fit the common diffusivity from calibration records.

        Writing ``u = sqrt(D)`` makes the prediction linear, ``value = u*q``,
        where ``q`` contains the known controls.  The supplied calibration
        uncertainties are used as inverse-variance weights, and the fitted
        diffusivity is constrained to the physically allowed interval.
        """
        records = list(records)
        if not records:
            raise ValueError("at least one calibration record is required")

        q_values = []
        values = []
        weights = []
        for record in records:
            controls = record["input"]
            q_values.append(_shape(controls["density"],
                                   controls["time_a"],
                                   controls["time_b"]))

            value = float(record["value"])
            sigma = float(record["sigma"])
            if not np.isfinite(value):
                raise ValueError("value must be finite")
            if not np.isfinite(sigma) or sigma <= 0:
                raise ValueError("sigma must be finite and positive")
            values.append(value)
            weights.append(1.0 / sigma**2)

        q_values = np.asarray(q_values, dtype=float)
        values = np.asarray(values, dtype=float)
        weights = np.asarray(weights, dtype=float)
        denominator = np.sum(weights * q_values * q_values)
        if not np.isfinite(denominator) or denominator <= 0:
            raise ValueError("calibration records do not identify diffusivity")

        u_raw = np.sum(weights * q_values * values) / denominator
        if not np.isfinite(u_raw):
            raise ValueError("calibration records do not identify diffusivity")
        u = np.clip(u_raw, np.sqrt(_D_MIN), np.sqrt(_D_MAX))
        self.diffusivity = float(u * u)
        return self

    def predict(self, experiments):
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        return predict_at(experiments, self.diffusivity)
