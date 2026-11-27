import numpy as np


def covariance(diffusivity, density, time_a, time_b):
    """Return the limiting covariance coefficient for one experiment.

    The deterministic initial lattice produces the sub-fractional Brownian
    covariance shape.  In particular, the two times enter through
    ``sqrt(time_a + time_b) - sqrt(abs(time_a - time_b))`` rather than the
    fractional Brownian shape ``sqrt(time_a) + sqrt(time_b) - ...``.
    """
    return (np.sqrt(diffusivity / np.pi) / density
            * (np.sqrt(time_a + time_b) - np.sqrt(abs(time_a - time_b))))


def predict_at(experiments, diffusivity):
    return np.asarray([
        covariance(float(diffusivity), float(e["density"]),
                   float(e["time_a"]), float(e["time_b"]))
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
            density = float(controls["density"])
            time_a = float(controls["time_a"])
            time_b = float(controls["time_b"])
            value = float(record["value"])
            sigma = float(record["sigma"])

            if not (np.isfinite(density) and density > 0):
                raise ValueError("density must be finite and positive")
            if not (np.isfinite(time_a) and np.isfinite(time_b)
                    and time_a > 0 and time_b > 0):
                raise ValueError("times must be finite and positive")
            if not (np.isfinite(value) and np.isfinite(sigma) and sigma > 0):
                raise ValueError("value must be finite and sigma must be positive")

            q_values.append((np.sqrt(time_a + time_b)
                             - np.sqrt(abs(time_a - time_b)))
                            / (density * np.sqrt(np.pi)))
            values.append(value)
            weights.append(1.0 / sigma**2)

        q_values = np.asarray(q_values, dtype=float)
        values = np.asarray(values, dtype=float)
        weights = np.asarray(weights, dtype=float)
        denominator = np.sum(weights * q_values * q_values)
        if not np.isfinite(denominator) or denominator <= 0:
            raise ValueError("calibration records do not identify diffusivity")

        u_raw = np.sum(weights * q_values * values) / denominator
        u = np.clip(u_raw, np.sqrt(0.8), np.sqrt(1.2))
        self.diffusivity = float(u * u)
        return self

    def predict(self, experiments):
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        return predict_at(experiments, self.diffusivity)
