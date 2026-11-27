"""Calibration and prediction for the ring-current apparatus.

At half filling, the leading weak-asymmetry, large-ring SCGF for the
normalization in the README is

    psi(E, lambda; D) = D * lambda * (lambda + 2 * E) / 4.

The only unknown in this expression is the common rate prefactor ``D``.
"""

import numpy as np


_D_MIN = 0.8
_D_MAX = 1.2


def _scgf_factor(field, bias):
    """Return the factor multiplying the diffusivity in the SCGF."""
    return bias * (bias + 2.0 * field) / 4.0


def predict_at(experiments, diffusivity):
    """Evaluate the leading large-ring SCGF at a common diffusivity.

    ``experiments`` may be any iterable of mappings with ``field`` and
    ``bias`` keys.  Constructing both arrays with ``np.asarray`` ensures that
    an empty iterable produces a one-dimensional empty NumPy array.
    """
    experiments = list(experiments)
    if not experiments:
        return np.empty(0, dtype=float)

    field = np.asarray([item["field"] for item in experiments], dtype=float)
    bias = np.asarray([item["bias"] for item in experiments], dtype=float)
    return np.asarray(diffusivity * _scgf_factor(field, bias), dtype=float)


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
        if not records:
            self.diffusivity = 1.0
            return self

        x = np.asarray([
            _scgf_factor(record["input"]["field"], record["input"]["bias"])
            for record in records
        ], dtype=float)
        y = np.asarray([record["value"] for record in records], dtype=float)
        sigma = np.asarray([record["sigma"] for record in records], dtype=float)

        # Ignore unusable measurements so that a degenerate calibration still
        # leaves a finite, physically valid parameter.
        usable = np.isfinite(x) & np.isfinite(y) & np.isfinite(sigma) & (sigma > 0)
        if np.any(usable):
            xu, yu, su = x[usable], y[usable], sigma[usable]
            weights = 1.0 / np.square(su)
            denominator = np.sum(weights * np.square(xu))
            if denominator > 0 and np.isfinite(denominator):
                estimate = np.sum(weights * xu * yu) / denominator
            else:
                estimate = 1.0
        else:
            estimate = 1.0

        if not np.isfinite(estimate):
            estimate = 1.0

        self.diffusivity = float(np.clip(estimate, 0.8, 1.2))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.diffusivity)
