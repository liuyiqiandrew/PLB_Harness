from functools import lru_cache
import numpy as np
from scipy.integrate import quad, solve_bvp


@lru_cache(256)
def response(radius, width, strength, slip):
    """Return the viscosity-independent response H for one experiment.

    The cache is useful because calibration and prediction commonly contain
    repeated geometries.  The arguments are scalar floats in the ranges
    documented by README.md.
    """
    if strength == 0:
        return 0.
    end = radius+width
    def equations(x, y):
        r = radius+width*x
        return np.array([y[1], -(2*width/r+2*strength*(1-x))*y[1]+2*width**2*y[0]/r**2])
    def boundary(left, right):
        return np.array([left[1], end*right[1]/width+2*right[0]-3*end])
    grid = np.linspace(0., 1., 129)
    r = radius+width*grid
    initial = np.array([r+radius**3/(2*r**2), width*(1-radius**3/r**3)])
    solution = solve_bvp(equations, boundary, grid, initial, tol=2e-10, max_nodes=10000)
    if not solution.success:
        raise RuntimeError(solution.message)
    beta = slip/radius
    drag = (1+2*beta)/(1+3*beta)
    # Radial component of the unit-translation reciprocal flow.  This is the
    # no-slip starter weight only when slip == 0.
    A = 3*radius*drag/2
    B = radius**3*(1-3*drag/2)
    def integrand(r):
        x = (r-radius)/width
        concentration = np.exp(-strength*(1-x)**2)*solution.sol(x)[0]
        derivative = -2*strength*(1-x)/width
        weight = r**2-A*r-B/r
        return weight*concentration*derivative
    return 2/(9*radius*drag)*quad(integrand, radius, end, epsabs=2e-11, epsrel=2e-11)[0]


def predict_at(experiments, viscosity):
    return np.array([response(e['radius'], e['width'], e['strength'], e['slip'])
                     for e in experiments])/viscosity


class Model:
    def __init__(self):
        self.viscosity = None

    def fit(self, records):
        # The model is linear in alpha = 1 / viscosity.  Use the supplied
        # independent uncertainties, then enforce the stated viscosity range.
        geometric = np.array([
            response(r['input']['radius'], r['input']['width'],
                     r['input']['strength'], r['input']['slip'])
            for r in records
        ], dtype=float)
        values = np.array([r['value'] for r in records], dtype=float)
        sigma = np.array([r['sigma'] for r in records], dtype=float)
        weights = 1/sigma**2
        alpha = np.sum(weights*geometric*values) / np.sum(weights*geometric**2)
        alpha = np.clip(alpha, 1/1.6, 1/0.8)
        self.viscosity = 1/alpha
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.viscosity)
