"""SCGF model and calibration interface for the ring-current apparatus."""
import numpy as np


def predict_at(experiments, diffusivity):
    """Evaluate the leading asymptotic SCGF for a batch of inputs.

    The hydrodynamic prediction at half filling is

        psi(E, lambda; D) = D * lambda * (lambda + 2 E) / 4.

    Constructing the arrays explicitly also ensures that an empty input batch
    produces a one-dimensional empty NumPy array.
    """
    field = np.asarray([e["field"] for e in experiments], dtype=float)
    bias = np.asarray([e["bias"] for e in experiments], dtype=float)
    return diffusivity*bias*(bias+2*field)/4


class Model:
    def __init__(self):
        self.diffusivity = 1.

    def fit(self, records):
        """Fit diffusivity by the documented heteroscedastic Gaussian MLE.

        Each calibration value has the linear form ``value = D * g + noise``,
        where ``g = bias * (bias + 2 * field) / 4``.  The known standard
        deviations supply the inverse-variance weights.  The physical bound
        on diffusivity is applied to the fitted parameter, not to predictions.
        """
        inputs = [record["input"] for record in records]
        g = predict_at(inputs, 1.0)
        values = np.asarray([record["value"] for record in records], dtype=float)
        sigma = np.asarray([record["sigma"] for record in records], dtype=float)

        weights = 1.0 / np.square(sigma)
        estimate = np.sum(weights * g * values) / np.sum(weights * np.square(g))
        self.diffusivity = float(np.clip(estimate, 0.8, 1.2))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.diffusivity)
