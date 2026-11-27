import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.special import exprel, hyp2f1, roots_legendre
from functools import lru_cache


@lru_cache(maxsize=None)
def coefficient(gamma,count,ratio):
    if count == 3:
        return three_ion_coefficient(gamma,ratio)
    length = np.log(ratio)
    if count == 1:
        slope = 2-gamma
        return -np.expm1(-2*length)*np.exp(slope*length)/(2*length*exprel(slope*length))
    a,b = 4-3*gamma,2-gamma
    def angular(gap):
        return hyp2f1(-gamma/2,-gamma/2,1,np.exp(-2*gap))
    partition = quad(lambda d: angular(d)*np.exp(b*d)*(length-d)*exprel(a*(length-d)),
                     0,length,epsabs=1e-11,epsrel=1e-11)[0]
    boundary = quad(lambda d: angular(d)*np.exp(b*d+a*(length-d)),
                    0,length,epsabs=1e-11,epsrel=1e-11)[0]
    return -np.expm1(-2*length)*boundary/(4*partition)


def predict_at(experiments,coupling):
    return np.asarray([coefficient(e['temperature_multiplier']*coupling,
                                  e['ion_count'],e['radius_ratio']) for e in experiments])


class Model:
    def __init__(self):
        self.coupling = None

    def fit(self,records):
        # The reference coupling is shared by all preparations.  The supplied
        # uncertainties are additive uncertainties in phi, so fit in the
        # corresponding standardized-residual metric.
        def objective(coupling):
            residuals = []
            for record in records:
                experiment = record['input']
                prediction = coefficient(
                    experiment['temperature_multiplier'] * coupling,
                    experiment['ion_count'],
                    experiment['radius_ratio'],
                )
                residuals.append(
                    (prediction - record['value']) / record['sigma']
                )
            residuals = np.asarray(residuals, dtype=float)
            return np.dot(residuals, residuals)

        result = minimize_scalar(
            objective,
            bounds=(0.7, 1.4),
            method='bounded',
            options={'xatol': 1e-12},
        )
        # Keep the public parameter as a scalar float, including if the
        # optimum happens to lie at a bound.
        self.coupling = float(np.clip(result.x, 0.7, 1.4))
        return self

    def predict(self,experiments):
        return predict_at(experiments,self.coupling)


@lru_cache(maxsize=None)
def nodes(order):
    x,w = roots_legendre(order)
    return (x+1)/2,w/2


def three_ion_coefficient(gamma,ratio,order=32):
    """Return the finite-cell coefficient for three mobile ions.

    After ordering the logarithmic radii, the two radial gaps determine the
    three pair distances.  The angular differences are not independent,
    however: if they are alpha and beta, the third one is alpha + beta.  The
    old implementation treated the three angular integrals as independent.
    The angular average below keeps this correlation exactly.
    """
    length = np.log(ratio)
    x,w = nodes(order)
    d1 = np.broadcast_to((length*x)[:,None],(order,order)).ravel()
    d2 = ((length-length*x)[:,None]*x[None,:]).ravel()
    weights = (length*(length-length*x)[:,None]*w[:,None]*w[None,:]).ravel()

    # For q=exp(-gap), write
    #
    #   (1 - 2 q cos(theta) + q^2)^(gamma/2)
    #       = sum_n c_n(q) exp(i n theta).
    #
    # Its non-negative Fourier coefficients are
    #   c_n = q^n (-p)_n/n! *
    #         2F1(n-p,-p;n+1;q^2),  p=gamma/2.
    # Thus the normalized two-angle average of the three pair factors is
    #   c_0(q1)c_0(q2)c_0(q3) + 2 sum_{n>0} c_n(q1)c_n(q2)c_n(q3).
    # This one-dimensional series converges rapidly because it contains the
    # product of three Fourier coefficients, even when a gap is small.
    modes = max(48, 2*order)
    p = gamma / 2.0
    n = np.arange(modes + 1, dtype=float)
    pochhammer_over_factorial = np.ones(modes + 1)
    if modes:
        k = np.arange(1, modes + 1, dtype=float)
        pochhammer_over_factorial[1:] = np.cumprod((k - 1.0 - p) / k)

    def fourier_coefficients(gap):
        q = np.exp(-gap)
        return (
            pochhammer_over_factorial[:,None]
            * q[None,:]**n[:,None]
            * hyp2f1(
                n[:,None] - p, -p, n[:,None] + 1.0, q[None,:]**2
            )
        )

    c1 = fourier_coefficients(d1)
    c2 = fourier_coefficients(d2)
    c3 = fourier_coefficients(d1 + d2)
    angular = c1[0]*c2[0]*c3[0]
    angular += 2.0*np.sum(c1[1:]*c2[1:]*c3[1:],axis=0)

    span = length-d1-d2
    slope = 6-6*gamma
    weight = weights*angular*np.exp((4-3*gamma)*d1+(2-gamma)*d2)
    partition = np.dot(weight,span*exprel(slope*span))
    boundary = np.dot(weight,np.exp(slope*span))
    return -np.expm1(-2*length)*boundary/(6*partition)
