import numpy as np


def response(e):
    """Mobility-independent heat-fluctuation rate factor.

    The preparation-specific mean heat rate is used to normalize the heat,
    so the mobility only appears as an overall multiplicative factor.
    """
    k = float(e['stiffness'])
    r = float(e['drive_ratio'])
    z = float(e['relative_heat'])
    root = np.sqrt((1.0 + r * r) * (1.0 + (r * z) ** 2))
    # Rationalizing the difference makes the exact minimum at z=1
    # numerically stable: root**2 - (1+r**2*z)**2 = r**2*(z-1)**2.
    rate = (r * r * (z - 1.0) ** 2) / (root + 1.0 + r * r * z)
    return k * rate


def predict_at(experiments, mobility):
    return mobility*np.asarray([response(e) for e in experiments])


class Model:
    def __init__(self):
        self.mobility = None

    def fit(self, records):
        # The calibration readings have independent known Gaussian errors,
        # hence the common-mobility maximum-likelihood estimate is weighted
        # least squares through the origin.
        factors = np.asarray([response(record['input']) for record in records],
                             dtype=float)
        values = np.asarray([record['value'] for record in records], dtype=float)
        sigmas = np.asarray([record['sigma'] for record in records], dtype=float)
        weights = 1.0 / (sigmas * sigmas)

        estimate = np.sum(weights * factors * values) / np.sum(weights * factors * factors)
        self.mobility = float(np.clip(estimate, 0.8, 1.3))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.mobility)
