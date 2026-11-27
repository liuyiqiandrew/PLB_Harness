"""Model for the large-ring current SCGF.

For the half-filled weakly asymmetric exclusion process in the question, the
leading large-ring result is

    psi(E, lambda; D) = D * lambda * (lambda + 2 * E) / 4.

Thus the calibration problem is a one-parameter, heteroscedastic linear
regression through the origin.  Keeping the basis function separate from the
prediction code makes it less likely that the fit and predictions acquire
different conventions for the counting field.
"""

import numpy as np


def _basis(experiments):
    """Return the coefficient multiplying ``D`` for each experiment."""
    # Materializing once also supports callers that provide an iterator, and
    # the explicit dtype gives an empty batch the required 1-D float shape.
    experiments = list(experiments)
    field = np.asarray([experiment["field"] for experiment in experiments],
                       dtype=float)
    bias = np.asarray([experiment["bias"] for experiment in experiments],
                      dtype=float)
    return bias * (bias + 2.0 * field) / 4.0


def predict_at(experiments, diffusivity):
    """Evaluate the leading asymptotic SCGF for a batch of inputs."""
    return float(diffusivity) * _basis(experiments)


class Model:
    def __init__(self):
        self.diffusivity = 1.

    def fit(self, records):
        """Fit ``D`` by the known-variance Gaussian maximum likelihood rule.

        If ``y_i = D g_i + noise_i`` and the standard deviation of the noise
        is ``sigma_i``, the unconstrained estimate is

            sum_i (g_i*y_i/sigma_i**2) / sum_i (g_i**2/sigma_i**2).

        The apparatus restricts D to [0.8, 1.2].  A calibration set with no
        information about D (including an empty set) leaves the finite default
        value unchanged.
        """
        records = list(records)
        if not records:
            return self

        inputs = [record["input"] for record in records]
        coefficient = _basis(inputs)
        values = np.asarray([record["value"] for record in records],
                            dtype=float)
        sigma = np.asarray([record["sigma"] for record in records],
                           dtype=float)

        weights = 1.0 / np.square(sigma)
        denominator = np.sum(weights * np.square(coefficient))
        if denominator > 0.0 and np.isfinite(denominator):
            estimate = (np.sum(weights * coefficient * values) /
                        denominator)
            if np.isfinite(estimate):
                self.diffusivity = float(np.clip(estimate, 0.8, 1.2))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.diffusivity)
