import numpy as np


def covariance(diffusivity, density, time_a, time_b):
    """Return the limiting tagged-particle covariance coefficient.

    The calibration and prediction times are the fixed multipliers in the
    simultaneous long-time scaling, so no finite-time simulation is needed.
    """
    return (
        np.sqrt(diffusivity / (2.0 * np.pi))
        / density
        * (np.sqrt(time_a) + np.sqrt(time_b) - np.sqrt(abs(time_a - time_b)))
    )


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
        """Fit the common diffusivity from independent calibration records.

        Writing ``q = sqrt(D)``, each observation is linear in the shared
        parameter q: ``value = design * q + error``.  The known per-record
        standard deviations therefore determine a one-parameter weighted
        least-squares estimate.  The physical diffusivity is constrained to
        the interval documented by the apparatus.
        """
        design = []
        values = []
        sigmas = []

        for record in records:
            inputs = record["input"]
            density = float(inputs["density"])
            time_a = float(inputs["time_a"])
            time_b = float(inputs["time_b"])
            sigma = float(record["sigma"])

            if not np.isfinite(density) or density <= 0.0:
                raise ValueError("density must be a positive finite number")
            if (
                not np.isfinite(time_a)
                or not np.isfinite(time_b)
                or time_a <= 0.0
                or time_b <= 0.0
            ):
                raise ValueError("times must be positive finite numbers")
            if not np.isfinite(sigma) or sigma <= 0.0:
                raise ValueError("sigma must be a positive finite number")

            # covariance(D, ...) = design * sqrt(D)
            design.append(
                (
                    np.sqrt(time_a)
                    + np.sqrt(time_b)
                    - np.sqrt(abs(time_a - time_b))
                )
                / (density * np.sqrt(2.0 * np.pi))
            )
            values.append(float(record["value"]))
            sigmas.append(sigma)

        if not design:
            raise ValueError("at least one calibration record is required")

        design = np.asarray(design, dtype=float)
        values = np.asarray(values, dtype=float)
        sigmas = np.asarray(sigmas, dtype=float)
        if not np.isfinite(values).all():
            raise ValueError("calibration values must be finite")

        weights = 1.0 / np.square(sigmas)
        denominator = np.sum(weights * np.square(design))
        if not np.isfinite(denominator) or denominator <= 0.0:
            raise ValueError("calibration records do not identify diffusivity")

        q_hat = np.sum(weights * design * values) / denominator
        if not np.isfinite(q_hat):
            raise ValueError("calibration fit is not finite")

        self.diffusivity = float(np.clip(q_hat * q_hat, 0.8, 1.2))
        return self

    def predict(self, experiments):
        if self.diffusivity is None:
            raise RuntimeError("fit must be called before predict")
        return predict_at(experiments, self.diffusivity)
