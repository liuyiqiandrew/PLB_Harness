"""Leading large-ring SCGF model for the calibrated apparatus."""

import numpy as np


_LOWER_DIFFUSIVITY = 0.8
_UPPER_DIFFUSIVITY = 1.2


def predict_at(experiments, diffusivity):
    """Evaluate the leading SCGF for a sequence of input dictionaries.

    At half filling the leading scaled cumulant generating function is

        psi(E, lambda; D) = D * lambda * (lambda + 2 E) / 4.

    ``np.asarray`` is deliberately given an explicit dtype so that an empty
    input produces a one-dimensional floating-point array as required by the
    public interface.
    """
    field = np.asarray([e["field"] for e in experiments], dtype=float)
    bias = np.asarray([e["bias"] for e in experiments], dtype=float)
    return np.asarray(diffusivity * bias * (bias + 2.0 * field) / 4.0,
                      dtype=float)


class Model:
    def __init__(self):
        self.diffusivity = 1.

    def fit(self, records):
        """Fit the common diffusivity by inverse-variance weighted least squares.

        The calibration model has no additive offset: each reported value is
        ``D * x + noise``, where ``x = lambda * (lambda + 2*E) / 4``.
        """
        x = []
        y = []
        sigma = []
        for record in records:
            field = float(record["input"]["field"])
            bias = float(record["input"]["bias"])
            x.append(bias * (bias + 2.0 * field) / 4.0)
            y.append(float(record["value"]))
            sigma.append(float(record["sigma"]))

        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)
        sigma = np.asarray(sigma, dtype=float)

        weights = 1.0 / np.square(sigma)
        denominator = np.sum(weights * np.square(x))
        estimate = np.sum(weights * x * y) / denominator
        self.diffusivity = float(np.clip(
            estimate, _LOWER_DIFFUSIVITY, _UPPER_DIFFUSIVITY
        ))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.diffusivity)
