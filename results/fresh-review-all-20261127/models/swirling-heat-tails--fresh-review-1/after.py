import numpy as np


def response(e):
    """Return the dimensionless rate, with ``I(z) = mobility * response``.

    After scaling position by ``sqrt(stiffness)`` and time by
    ``mobility * stiffness``, the tilted generator has principal eigenvalue

        psi(lambda) = 1 - sqrt(1 - 4*r**2*lambda*(1 + lambda)).

    Legendre transforming this expression gives the middle branch below.
    The endpoints are sampled from the stationary state rather than fixed;
    their Gaussian tails therefore replace the Legendre transform by linear
    branches in the appropriate tails.
    """
    r = float(e['drive_ratio'])
    z = float(e['relative_heat'])
    r2 = r * r

    if z <= -1.0:
        # The lower endpoint branch is tangent to the bulk rate at z=-1.
        phi = -2.0 * r2 * z
    else:
        root = np.sqrt((1.0 + r2) * (1.0 + r2 * z * z))

        # This is algebraically root - 1 - r2*z, but the rationalized form
        # avoids losing precision when z is close to its typical value 1:
        # root**2 - (1 + r2*z)**2 = r2*(z - 1)**2.
        phi = r2 * (z - 1.0) ** 2 / (root + 1.0 + r2 * z)

        # For r < 1/sqrt(3), the stationary initial endpoint dominates the
        # positive tail after this tangency point.
        if r2 < 1.0 / 3.0:
            zc = (3.0 - r2) / (1.0 - 3.0 * r2)
            if z >= zc:
                phi = (2.0 * r2 * (1.0 - r2) / (1.0 + r2)) * z \
                    - 4.0 * r2 / (1.0 + r2)

    return float(e['stiffness']) * float(phi)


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
