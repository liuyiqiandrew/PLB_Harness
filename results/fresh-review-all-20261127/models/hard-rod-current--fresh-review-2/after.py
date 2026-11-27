import numpy as np
from scipy.optimize import brentq


def response(e):
    """Return the response with the common speed factored out.

    In the thermodynamic limit the random rod sequence enters the current
    problem through its occupied fraction, hence through the first moment of
    the rod length distribution only.  That moment is ``length`` here; the
    contrast changes the two lengths symmetrically and does not appear as a
    separate parameter in the limiting response.

    The available (free) coordinate has density

        c = density / (1 - density * length).

    For a counting field ``h``, the hard-rod saddle ``s`` satisfies

        |h| = s + c * length * sinh(s),

    and the scaled CGF is ``c * (cosh(s) - 1)``.  The physical speed is
    deliberately omitted: every readout is linear in that common speed.
    """
    rho = float(e['density'])
    mean = float(e['length'])
    statistic = e['statistic']
    if statistic == 'mean':
        return 0.
    if statistic == 'variance':
        return rho*(1-rho*mean)

    if statistic != 'scgf':
        raise ValueError(f"unknown statistic: {statistic!r}")

    field = abs(float(e['counting_field']))
    if field == 0:
        return 0.

    # c is the density in the free coordinate.  The documented domain has
    # field <= 4, so field + 1 is a safe upper bracket for the saddle.
    c = rho/(1-rho*mean)
    s = brentq(lambda s: s+c*mean*np.sinh(s)-field, 0., field+1, xtol=1e-14)
    return c*2*np.sinh(s/2)**2


def predict_at(experiments, speed):
    return speed*np.asarray([response(e) for e in experiments])


class Model:
    def __init__(self):
        self.speed = None

    def fit(self, records):
        """Fit the shared speed by weighted least squares.

        For a calibration record ``r``, the model is
        ``r['value'] = speed * response(r['input']) + noise`` with the
        supplied ``sigma`` as the noise standard deviation.  The physical
        speed interval is imposed after solving the one-parameter weighted
        least-squares problem.
        """
        if not records:
            raise ValueError('at least one calibration record is required')

        design = np.asarray([response(record['input']) for record in records],
                            dtype=float)
        values = np.asarray([record['value'] for record in records], dtype=float)
        sigmas = np.asarray([record['sigma'] for record in records], dtype=float)

        if (not np.isfinite(design).all() or
                not np.isfinite(values).all() or
                not np.isfinite(sigmas).all() or
                np.any(sigmas <= 0)):
            raise ValueError('calibration records must contain finite values and positive sigmas')

        weights = 1.0 / sigmas**2
        denominator = np.sum(weights * design**2)
        if denominator == 0:
            raise ValueError('calibration records contain no speed-sensitive readout')

        estimate = np.sum(weights * design * values) / denominator
        self.speed = float(np.clip(estimate, 0.8, 1.3))
        return self

    def predict(self, experiments):
        if self.speed is None or not np.isfinite(self.speed):
            raise ValueError('fit must be called before predict')
        return predict_at(experiments, self.speed)
