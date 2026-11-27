from functools import lru_cache

import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.special import exprel, factorial, hyp2f1, poch, roots_legendre


@lru_cache(maxsize=None)
def coefficient(gamma,count,ratio):
    """Finite-cell osmotic coefficient for one, two, or three ions.

    Set t=log(r/a), so that the moving outer wall is t=log(R/a).
    Differentiating the resulting configurational integral with respect to
    that upper limit gives the pressure.  The disk radius drops out after
    this change of variables, as required by the scale-free logarithmic
    interaction.
    """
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
    return np.asarray(
        [coefficient(e['temperature_multiplier'] * coupling,
                     e['ion_count'], e['radius_ratio'])
         for e in experiments],
        dtype=float,
    )


class Model:
    def __init__(self):
        self.coupling = None

    def fit(self,records):
        # The disk radius is deliberately absent here.  Scaling every radial
        # coordinate by a leaves the configurational integral dependent only
        # on R/a, so it cannot provide an additional fit parameter.
        records = list(records)
        inputs = [record['input'] for record in records]
        observed = np.asarray([record['value'] for record in records], dtype=float)
        sigma = np.asarray([record['sigma'] for record in records], dtype=float)

        def objective(coupling):
            fitted = predict_at(inputs, coupling)
            residual = (fitted - observed) / sigma
            return float(np.dot(residual, residual))

        result = minimize_scalar(
            objective,
            bounds=(0.7, 1.4),
            method='bounded',
            options={'xatol': 1e-10},
        )
        # Include the endpoints explicitly.  This also keeps the parameter
        # valid if the data happen to make the likelihood monotone.
        candidates = [(result.fun, result.x)]
        for endpoint in (0.7, 1.4):
            candidates.append((objective(endpoint), endpoint))
        _, best = min(candidates, key=lambda item: item[0])
        self.coupling = float(best)
        return self

    def predict(self,experiments):
        return predict_at(experiments,self.coupling)


@lru_cache(maxsize=None)
def nodes(order):
    x,w = roots_legendre(order)
    return (x+1)/2,w/2


def three_ion_coefficient(gamma,ratio,order=32):
    """Three-ion coefficient, retaining the common angular variables.

    The radial variables are ordered, t1 <= t2 <= t3.  For fixed radial
    gaps, the three pair factors share two angular differences; their
    angular average is therefore a *coupled* Fourier sum.  Averaging the
    three pair factors independently would incorrectly discard the finite-N
    ion-ion correlations.
    """
    length = np.log(ratio)
    x,w = nodes(order)
    d1 = np.broadcast_to((length*x)[:,None],(order,order)).ravel()
    d2 = ((length-length*x)[:,None]*x[None,:]).ravel()
    weights = (length*(length-length*x)[:,None]*w[:,None]*w[None,:]).ravel()
    # If f_d(theta) is expanded as sum_n c_n(d) exp(i*n*theta), the coupled
    # angular average is sum_n c_n(d1)c_n(d2)c_n(d1+d2).  The coefficients
    # are real and even, hence the factor two below.  The 65 retained modes
    # make the truncation error negligible over the complete input domain,
    # including the small-gap corner where q=exp(-d) is closest to one.
    modes = np.arange(65)[:, None]

    # factorial(modes) is evaluated separately to avoid an object array from
    # scipy's factorial on a two-dimensional integer array.
    factorials = factorial(modes, exact=False)
    def coeff(gaps):
        nu = gamma/2
        q = np.exp(-gaps)
        with np.errstate(over='ignore', invalid='ignore'):
            return (poch(-nu, modes) / factorials * q[None, :]**modes
                    * hyp2f1(modes-nu, -nu, modes+1, q[None, :]**2))

    c1 = coeff(d1)
    c2 = coeff(d2)
    c3 = coeff(d1+d2)
    angular = c1[0]*c2[0]*c3[0]
    angular += 2*np.sum(c1[1:]*c2[1:]*c3[1:], axis=0)
    span = length-d1-d2
    slope = 6-6*gamma
    weight = weights*angular*np.exp((4-3*gamma)*d1+(2-gamma)*d2)
    partition = np.dot(weight,span*exprel(slope*span))
    boundary = np.dot(weight,np.exp(slope*span))
    return -np.expm1(-2*length)*boundary/(6*partition)
