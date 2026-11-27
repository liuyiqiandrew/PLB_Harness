import numpy as np


def response(e):
    """Return the mobility-independent part of the reported rate.

    For ``a = drive_ratio``, the heat SCGF is

        mu * stiffness * (1 - sqrt(1 - 4*a**2*s*(1+s))).

    Legendre transforming it and using the preparation's mean heat rate
    ``q_bar = 2*mu*stiffness*a**2`` gives the expression below.  The
    rationalized form is important near ``z=1``: the rate is exactly zero
    there, and directly subtracting two nearly equal numbers loses useful
    precision.
    """
    a = float(e['drive_ratio'])
    z = float(e['relative_heat'])
    k = float(e['stiffness'])

    root = np.sqrt((1.0 + a * a) * (1.0 + (a * z) ** 2))
    numerator = a * a * (z - 1.0) ** 2
    denominator = root + 1.0 + a * a * z
    return k * numerator / denominator


def predict_at(experiments, mobility):
    return float(mobility) * np.asarray([response(e) for e in experiments], dtype=float)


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
        estimate = np.dot(weights * h, y) / np.dot(weights * h, h)
        self.mobility = float(np.clip(estimate, 0.8, 1.3))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.mobility)
