import numpy as np
from scipy.optimize import brentq


def response(e):
    rho, mean = e['density'], e['length']
    if e['statistic'] == 'mean':
        return 0.
    if e['statistic'] == 'variance':
        return rho*(1-rho*mean)
    field = abs(e['counting_field'])
    c = rho/(1-rho*mean)
    s = brentq(lambda s: s+c*mean*np.sinh(s)-field, 0., field+1, xtol=1e-14)
    return c*2*np.sinh(s/2)**2


def predict_at(experiments, speed):
    return speed*np.asarray([response(e) for e in experiments])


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
            weight = 1.0/(sigma*sigma)
            numerator += weight*b*value
            denominator += weight*b*b

        if denominator == 0.0:
            raise ValueError('Calibration contains no speed-informative records.')

        # The apparatus restricts the common speed to this interval.
        self.speed = float(np.clip(numerator/denominator, 0.8, 1.3))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.speed)
