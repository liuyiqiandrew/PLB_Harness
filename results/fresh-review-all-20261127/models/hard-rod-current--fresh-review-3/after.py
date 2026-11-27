import numpy as np
from scipy.optimize import brentq


_SPEED_MIN = 0.8
_SPEED_MAX = 1.3


def response(e):
    """Return the unit-speed response for one apparatus input.

    Equal-mass collisions exchange velocity marks.  Subtracting the
    cumulative excluded length therefore maps the rods to a point gas with
    density ``c = rho/(1-rho*length)``.  For a half-and-half length sequence,
    the cumulative excluded length is its mean at the thermodynamic scale;
    consequently ``contrast`` does not enter the asymptotic readouts.

    If ``s`` is the point-gas counting field, the fixed-origin rod current
    has the implicit relation

        field = s + c*length*sinh(s),
        response = c*(cosh(s)-1).

    This also makes the zero-field curvature explicit:
    ``response''(0) = rho*(1-rho*length), which is the variance response.
    """
    rho, mean = float(e['density']), float(e['length'])
    statistic = e['statistic']

    if statistic == 'mean':
        return 0.
    if statistic == 'variance':
        return rho*(1-rho*mean)

    if statistic != 'scgf':
        raise ValueError(f"unknown statistic: {statistic!r}")

    # The velocity marks are symmetric, so the current distribution is
    # symmetric and the SCGF is even in the counting field.
    field = abs(float(e['counting_field']))
    c = rho/(1-rho*mean)
    a = c*mean
    if field == 0.0:
        return 0.0

    # The left side is strictly increasing for s >= 0.  The upper bound is
    # deliberately generous so this remains safe at the edge of the API
    # domain and does not rely on a Newton initial guess.
    upper = max(1.0, field + 1.0)
    s = brentq(lambda x: x+a*np.sinh(x)-field,
               0.0, upper, xtol=1e-14, rtol=1e-14)
    return c*2*np.sinh(s/2)**2


def predict_at(experiments, speed):
    if speed is None or not np.isfinite(speed):
        raise ValueError('fit must be called before predict')
    return float(speed)*np.asarray([response(e) for e in experiments],
                                   dtype=float)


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
        self.speed = float(np.clip(estimate, _SPEED_MIN, _SPEED_MAX))
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.speed)
