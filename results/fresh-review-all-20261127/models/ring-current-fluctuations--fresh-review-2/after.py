"""Leading large-ring SCGF model for the calibrated apparatus.

At half filling, the leading current SCGF is particularly simple.  The
successful-jump rate per bond is proportional to ``rho * (1-rho) = 1/4``;
expanding the weak field and the current tilt (both are of order ``1/L``)
and applying the extra factor of ``L`` from the definition of ``psi`` gives

    psi(E, lambda; D) = D * lambda * (lambda + 2 * E) / 4.

The same expression also makes the current fluctuation symmetry manifest:
it is invariant under ``lambda -> -2*E-lambda``.
"""

import numpy as np


_LOWER_DIFFUSIVITY = 0.8
_UPPER_DIFFUSIVITY = 1.2


def _scgf_basis(experiments):
    """Return the input-dependent factor multiplying the diffusivity."""
    # Constructing the arrays from comprehensions, rather than converting a
    # list of dictionaries directly, also supports tuples and other iterable
    # input containers.  Explicit dtype is important for the empty case.
    items = list(experiments)
    field = np.asarray([item["field"] for item in items], dtype=float)
    bias = np.asarray([item["bias"] for item in items], dtype=float)
    return bias * (bias + 2.0 * field) / 4.0


def predict_at(experiments, diffusivity):
    """Evaluate the leading SCGF for a sequence of input dictionaries."""
    basis = _scgf_basis(experiments)
    return np.asarray(float(diffusivity) * basis, dtype=float)


class Model:
    def __init__(self):
        self.diffusivity = 1.

    def fit(self, records):
        """Fit the common diffusivity by inverse-variance weighted least squares.

        The calibration model has no additive offset: each reported value is
        ``D * x + noise``, where ``x`` is the SCGF basis above.  Repeated
        records therefore contribute independently through their inverse
        variance weights.
        """
        basis = []
        values = []
        sigmas = []
        for record in records:
            input_value = record["input"]
            field = float(input_value["field"])
            bias = float(input_value["bias"])
            basis.append(bias * (bias + 2.0 * field) / 4.0)
            values.append(float(record["value"]))
            sigmas.append(float(record["sigma"]))

        x = np.asarray(basis, dtype=float)
        y = np.asarray(values, dtype=float)
        sigma = np.asarray(sigmas, dtype=float)

        # A normal calibration has positive finite errors and at least one
        # informative input.  Keeping the initialized value for an empty or
        # entirely uninformative record set makes the public parameter
        # contract hold even for such a degenerate call.
        if x.size == 0:
            return self

        weights = 1.0 / np.square(sigma)
        denominator = np.sum(weights * np.square(x))
        if not np.isfinite(denominator) or denominator <= 0.0:
            return self

        estimate = np.sum(weights * x * y) / denominator
        if not np.isfinite(estimate):
            return self
        self.diffusivity = float(np.clip(
            estimate, _LOWER_DIFFUSIVITY, _UPPER_DIFFUSIVITY
        ))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.diffusivity)
