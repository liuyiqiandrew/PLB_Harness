import numpy as np


def response(e):
    """Return the rate function with the common mobility factored out.

    In units of ``s = mobility * stiffness * t``, the SCGF of the heat is

        psi(lambda) = 1 - sqrt(1 - 4*r**2*lambda*(1 + lambda)).

    Its mean heat rate is ``2*r**2`` in these units.  Legendre transforming
    after setting ``Q/(mean(Q)*t) = z`` therefore gives

        J(z) = sqrt((1+r**2)*(1+r**2*z**2)) - 1 - r**2*z.

    The physical-time rate is mobility * stiffness * J(z).  The expression
    below uses the equivalent rationalized form.  Besides avoiding a
    subtraction of two nearly equal numbers near z=1, this makes the exact
    zero at the typical value z=1 explicit.
    """
    k = float(e['stiffness'])
    r = float(e['drive_ratio'])
    z = float(e['relative_heat'])
    r2 = r * r

    root = np.sqrt((1.0 + r2) * (1.0 + (r * z) ** 2))
    denominator = root + 1.0 + r2 * z
    rate_factor = r2 * (z - 1.0) ** 2 / denominator
    return k * rate_factor


def predict_at(experiments, mobility):
    return mobility*np.asarray([response(e) for e in experiments])


class Model:
    def __init__(self):
        self.mobility = None

    def fit(self, records):
        # The calibration readings have independent known Gaussian errors.
        # Since every prediction is mobility * response(input), the
        # maximum-likelihood estimate is weighted least squares through zero.
        factors = np.asarray([response(record['input']) for record in records],
                             dtype=float)
        values = np.asarray([record['value'] for record in records], dtype=float)
        sigmas = np.asarray([record['sigma'] for record in records], dtype=float)
        weights = 1.0 / (sigmas * sigmas)

        estimate = np.dot(weights * factors, values) / np.dot(
            weights * factors, factors
        )
        self.mobility = float(np.clip(estimate, 0.8, 1.3))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.mobility)
