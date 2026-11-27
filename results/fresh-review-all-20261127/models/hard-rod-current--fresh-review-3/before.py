import numpy as np
from scipy.optimize import brentq


def response(e):
    """Return the unit-speed response for one apparatus input.

    The rod mixture reduces to a point gas in the free length.  The exact
    half-and-half preparation makes the relevant rod length its mean, so the
    contrast does not enter any of the three asymptotic readouts.
    """
    rho, mean = float(e['density']), float(e['length'])
    statistic = e['statistic']

    if statistic == 'mean':
        return 0.
    if statistic == 'variance':
        return rho*(1-rho*mean)

    if statistic != 'scgf':
        raise ValueError(f"unknown statistic: {statistic!r}")

    field = abs(float(e['counting_field']))
    c = rho/(1-rho*mean)
    a = c*mean
    s = brentq(lambda s: s+a*np.sinh(s)-field,
               0., field+1., xtol=1e-14, rtol=1e-14)
    return c*2*np.sinh(s/2)**2


def predict_at(experiments, speed):
    return speed*np.asarray([response(e) for e in experiments])


class Model:
    def __init__(self):
        self.speed = None

    def fit(self, records):
        # Every unit-speed response is linear in the common speed.  The
        # calibration errors are independent Gaussians with known standard
        # deviations, so this is the one-parameter weighted least-squares
        # estimate.  Mean records have zero response and correctly contribute
        # no information about the speed.
        g = np.asarray([response(record['input']) for record in records],
                       dtype=float)
        y = np.asarray([record['value'] for record in records], dtype=float)
        sigma = np.asarray([record['sigma'] for record in records],
                           dtype=float)

        weights = 1.0 / np.square(sigma)
        denominator = np.sum(weights * np.square(g))
        if not np.isfinite(denominator) or denominator <= 0.0:
            raise ValueError('calibration contains no usable speed information')

        estimate = np.sum(weights * g * y) / denominator
        self.speed = float(np.clip(estimate, 0.8, 1.3))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.speed)
