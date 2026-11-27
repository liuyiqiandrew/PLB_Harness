import numpy as np


def response(e):
    """Return the mobility-independent part of the reported rate."""
    a = e['drive_ratio']
    z = e['relative_heat']
    return e['stiffness'] * (
        np.sqrt((1.0 + a * a) * (1.0 + (a * z) ** 2))
        - a * a * z
        - 1.0
    )


def predict_at(experiments, mobility):
    return mobility*np.asarray([response(e) for e in experiments])


class Model:
    def __init__(self):
        self.mobility = None

    def fit(self, records):
        # Every calibration value is a noisy observation of mobility * h_i,
        # where h_i is fixed by that preparation.  The known sigma values give
        # the one-parameter weighted least-squares estimate directly.
        h = np.asarray([response(record['input']) for record in records], dtype=float)
        y = np.asarray([record['value'] for record in records], dtype=float)
        sigma = np.asarray([record['sigma'] for record in records], dtype=float)

        weights = 1.0 / (sigma * sigma)
        estimate = np.sum(weights * h * y) / np.sum(weights * h * h)
        self.mobility = float(np.clip(estimate, 0.8, 1.3))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.mobility)
