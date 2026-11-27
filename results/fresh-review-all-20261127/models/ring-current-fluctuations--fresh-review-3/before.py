"""SCGF model and calibration interface for the ring-current apparatus."""
import numpy as np


def predict_at(experiments, diffusivity):
    """Evaluate the leading large-ring SCGF at a common diffusivity.

    The asymptotic expression from the apparatus derivation is

        psi(E, lambda; D) = D * lambda * (lambda + 2 * E) / 4.

    Building the arrays from the input records also makes an empty input
    naturally produce an empty one-dimensional NumPy array.
    """
    field = np.asarray([e["field"] for e in experiments], dtype=float)
    bias = np.asarray([e["bias"] for e in experiments], dtype=float)
    return diffusivity*bias*(bias+2*field)/4


class Model:
    def __init__(self):
        self.diffusivity = 1.

    def fit(self, records):
        """Fit the common diffusivity by inverse-variance weighted least squares.

        Each calibration value has the form ``value = D * x + error`` where
        ``x = bias * (bias + 2 * field) / 4``.  The physical parameter bounds
        are applied after the unconstrained fit, as specified by the model.
        """
        records = list(records)
        x = np.asarray([
            record["input"]["bias"]
            * (record["input"]["bias"] + 2 * record["input"]["field"])
            / 4
            for record in records
        ], dtype=float)
        y = np.asarray([record["value"] for record in records], dtype=float)
        sigma = np.asarray([record["sigma"] for record in records], dtype=float)

        weights = 1.0 / np.square(sigma)
        denominator = np.sum(weights * np.square(x))
        if denominator > 0 and np.isfinite(denominator):
            estimate = np.sum(weights * x * y) / denominator
        else:
            # A dataset with no informative finite-sigma records has no
            # identifiable slope; retain a valid neutral physical value.
            estimate = 1.0

        if not np.isfinite(estimate):
            estimate = 1.0

        self.diffusivity = float(np.clip(estimate, 0.8, 1.2))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.diffusivity)
