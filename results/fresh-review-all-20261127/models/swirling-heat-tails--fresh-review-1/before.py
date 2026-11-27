import numpy as np


def response(e):
    """Return the response coefficient I(z) / mobility.

    The unconditioned endpoints make the rate linear in the far tails.  For
    small drive ratios there is also an upper linear branch, caused by the
    stationary Gaussian endpoint tail.
    """
    r = float(e['drive_ratio'])
    z = float(e['relative_heat'])

    if z <= -1.0:
        phi = -2.0 * r * r * z
    else:
        phi = np.sqrt((1.0 + r * r) * (1.0 + r * r * z * z)) \
            - r * r * z - 1.0

        if r < 1.0 / np.sqrt(3.0):
            zc = (3.0 - r * r) / (1.0 - 3.0 * r * r)
            if z >= zc:
                phi = (2.0 * r * r * (1.0 - r * r) / (1.0 + r * r)) * z \
                    - 4.0 * r * r / (1.0 + r * r)

    return float(e['stiffness']) * phi


def predict_at(experiments, mobility):
    return mobility*np.asarray([response(e) for e in experiments])


class Model:
    def __init__(self):
        self.mobility = None

    def fit(self, records):
        x = np.asarray([response(record['input']) for record in records], dtype=float)
        y = np.asarray([record['value'] for record in records], dtype=float)
        sigma = np.asarray([record['sigma'] for record in records], dtype=float)

        weights = 1.0 / (sigma * sigma)
        estimate = np.sum(weights * x * y) / np.sum(weights * x * x)
        self.mobility = float(np.clip(estimate, 0.8, 1.3))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.mobility)
