import numpy as np
from scipy.optimize import brentq


def response(e):
    """Return the response for unit common speed.

    Put ``c = density/(1-density*length)``.  In the thermodynamic,
    annealed preparation the two rod species enter through their mean
    length only.  The dimensionless SCGF is conveniently parameterized by
    ``s``:

        field = s + c*length*sinh(s)
        scgf  = c*(cosh(s)-1).

    The variance is the second derivative at zero.  The mean vanishes by
    velocity-reversal symmetry.
    """
    rho = float(e['density'])
    mean_length = float(e['length'])
    statistic = e['statistic']

    if statistic == 'mean':
        return 0.0
    if statistic == 'variance':
        return rho * (1.0 - rho * mean_length)
    if statistic != 'scgf':
        raise ValueError(f"Unknown statistic: {statistic!r}")

    field = abs(float(e['counting_field']))
    c = rho / (1.0 - rho * mean_length)

    # The root is unique for s >= 0.  The stated input domain has field <= 4,
    # so field+1 is a safe upper bracket; the special case also avoids asking
    # a root finder to distinguish two identical zero endpoints.
    if field == 0.0:
        return 0.0
    s = brentq(
        lambda x: x + c * mean_length * np.sinh(x) - field,
        0.0,
        field + 1.0,
        xtol=1e-14,
        rtol=1e-14,
    )
    return c * 2.0 * np.sinh(0.5 * s) ** 2


def predict_at(experiments, speed):
    return float(speed) * np.asarray([response(e) for e in experiments], dtype=float)


class Model:
    def __init__(self):
        self.speed = None

    def fit(self, records):
        # Every nonzero response is linear in the common speed.  In
        # particular, ``mean`` records carry no information about the speed:
        # velocity-reversal symmetry makes their model value exactly zero.
        # Fit the remaining records by the stated inverse-variance weighted
        # least-squares criterion.
        numerator = 0.0
        denominator = 0.0
        for record in records:
            b = float(response(record['input']))
            if b == 0.0:
                continue

            sigma = float(record['sigma'])
            value = float(record['value'])
            if not np.isfinite(sigma) or sigma <= 0.0:
                raise ValueError('Record sigma must be a positive finite number.')
            weight = 1.0/(sigma*sigma)
            numerator += weight*b*value
            denominator += weight*b*b

        if denominator == 0.0:
            raise ValueError('Calibration contains no speed-informative records.')

        # The apparatus restricts the common speed to this interval.
        self.speed = float(np.clip(numerator/denominator, 0.8, 1.3))
        return self

    def predict(self, experiments):
        if self.speed is None:
            raise ValueError('Model must be fitted before prediction.')
        return predict_at(experiments, self.speed)
