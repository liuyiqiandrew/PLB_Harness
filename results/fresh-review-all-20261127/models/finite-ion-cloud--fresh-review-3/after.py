from functools import lru_cache

import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.special import exprel, gammaln, hyp2f1, poch, roots_legendre


def _one_ion_coefficient(gamma, length):
    slope = 2.0 - gamma
    # E(slope, length) = length * exprel(slope * length).
    return (-np.expm1(-2.0 * length) * np.exp(slope * length) /
            (2.0 * length * exprel(slope * length)))


def _two_ion_coefficient(gamma, length):
    a = 4.0 - 3.0 * gamma
    b = 2.0 - gamma

    def angular(gap):
        return hyp2f1(-gamma / 2.0, -gamma / 2.0, 1.0,
                      np.exp(-2.0 * gap))

    partition = quad(
        lambda d: angular(d) * np.exp(b * d) *
        (length - d) * exprel(a * (length - d)),
        0.0, length, epsabs=2e-11, epsrel=2e-11, limit=150)[0]
    boundary = quad(
        lambda d: angular(d) * np.exp(b * d + a * (length - d)),
        0.0, length, epsabs=2e-11, epsrel=2e-11, limit=150)[0]
    return -np.expm1(-2.0 * length) * boundary / (4.0 * partition)


def _fourier_coefficients(gamma, gaps, modes):
    """Fourier coefficients of |1-exp(-d+i theta)|**gamma."""
    p = gamma / 2.0
    d = np.asarray(gaps, dtype=float)
    q = np.exp(-d)
    n = np.arange(modes + 1, dtype=float)
    # The closed form follows by multiplying the two binomial series:
    # c_n = q**n (-p)_n/n! * 2F1(n-p,-p;n+1;q**2).
    prefactor = poch(-p, n) * np.exp(-gammaln(n + 1.0))
    return (np.exp(-d[:, None] * n[None, :]) * prefactor[None, :] *
            hyp2f1(n[None, :] - p, -p, n[None, :] + 1.0,
                   q[:, None] ** 2))


def _correlated_angular_factor(gamma, d1, d2, modes=128):
    """Evaluate the exact correlated angular factor J_gamma(d1,d2)."""
    d1 = np.asarray(d1, dtype=float).ravel()
    d2 = np.asarray(d2, dtype=float).ravel()
    c1 = _fourier_coefficients(gamma, tuple(d1.tolist()), modes)
    c2 = _fourier_coefficients(gamma, tuple(d2.tolist()), modes)
    c3 = _fourier_coefficients(gamma, tuple((d1 + d2).tolist()), modes)
    products = c1 * c2 * c3
    return products[:, 0] + 2.0 * np.sum(products[:, 1:], axis=1)


@lru_cache(maxsize=None)
def _radial_nodes(order):
    x, w = roots_legendre(order)
    return (x + 1.0) / 2.0, w / 2.0


# Retain the starter's helper name for callers that used it directly.
def nodes(order):
    return _radial_nodes(order)


@lru_cache(maxsize=None)
def three_ion_coefficient(gamma, ratio, order=32):
    """Return the finite-cell coefficient for three ions.

    Put the radial coordinates in increasing order and write
    ``d1 = log(r2/r1)``, ``d2 = log(r3/r2)``.  After the angular
    coordinates have been integrated out, the configurational integral is
    over the triangle ``d1 >= 0, d2 >= 0, d1 + d2 <= L``.  Its derivative
    with respect to ``L`` is just the boundary integral used below.  This is
    important: differentiating an infinite-cell approximation would miss
    the finite outer-wall contribution to the pressure.
    """
    length = np.log(ratio)
    x, w = _radial_nodes(order)

    # Map the unit square to d1 >= 0, d2 >= 0, d1+d2 <= length.
    d1 = (length * x)[:, None] * np.ones((1, order))
    d2 = (length - length * x)[:, None] * x[None, :]
    d1 = d1.ravel()
    d2 = d2.ravel()
    weights = (length * (length - length * x)[:, None] *
               w[:, None] * w[None, :]).ravel()

    # The product of three Fourier coefficient sequences is rapidly
    # convergent, including at the small-gap end.
    angular = _correlated_angular_factor(gamma, d1, d2, modes=128)
    span = length - d1 - d2
    radial = np.exp((4.0 - 3.0 * gamma) * d1 +
                    (2.0 - gamma) * d2)
    slope = 6.0 - 6.0 * gamma
    weighted = weights * angular * radial
    partition = np.dot(weighted, span * exprel(slope * span))
    boundary = np.dot(weighted, np.exp(slope * span))
    return (-np.expm1(-2.0 * length) * boundary /
            (6.0 * partition))


@lru_cache(maxsize=None)
def coefficient(gamma, count, ratio):
    length = np.log(ratio)
    if count == 1:
        return _one_ion_coefficient(gamma, length)
    if count == 2:
        return _two_ion_coefficient(gamma, length)
    if count == 3:
        return three_ion_coefficient(gamma, ratio)
    raise ValueError('ion_count must be 1, 2, or 3')


def predict_at(experiments, coupling):
    if coupling is None or not np.isfinite(coupling):
        raise ValueError('fit the model before calling predict')
    values = [coefficient(float(e['temperature_multiplier']) * coupling,
                          int(e['ion_count']), float(e['radius_ratio']))
              for e in experiments]
    return np.asarray(values, dtype=float)


class Model:
    def __init__(self):
        self.coupling = None

    def fit(self, records):
        """Fit the shared reference coupling by bounded weighted least squares."""
        records = list(records)

        def objective(coupling):
            residuals = []
            for record in records:
                inp = record['input']
                predicted = coefficient(
                    float(inp['temperature_multiplier']) * coupling,
                    int(inp['ion_count']), float(inp['radius_ratio']))
                residuals.append((predicted - float(record['value'])) /
                                 float(record['sigma']))
            residuals = np.asarray(residuals)
            return float(np.dot(residuals, residuals))

        result = minimize_scalar(objective, bounds=(0.7, 1.4),
                                 method='bounded',
                                 options={'xatol': 1e-12, 'maxiter': 200})
        # Explicitly include the endpoints in case the optimum is on a bound.
        candidates = [(result.fun, result.x),
                      (objective(0.7), 0.7),
                      (objective(1.4), 1.4)]
        self.coupling = float(min(candidates, key=lambda item: item[0])[1])
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.coupling)
