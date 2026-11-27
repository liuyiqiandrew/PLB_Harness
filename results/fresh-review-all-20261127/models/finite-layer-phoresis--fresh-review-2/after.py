from functools import lru_cache
import numpy as np
from scipy.integrate import quad, solve_bvp


@lru_cache(256)
def response(radius, width, strength, slip):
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
    # The reciprocal problem is a stationary sphere in a uniform stream.  For
    # a Navier-slip sphere its radial velocity (divided by the stream speed)
    # is
    #
    #   cos(theta) * (1 - A*a/r + B*a**3/r**3),
    #   A = 3/2 * (1 + 2*b/a)/(1 + 3*b/a),
    #   B = 1/2 / (1 + 3*b/a).
    #
    # The same solution gives the drag factor D=(1+2*b/a)/(1+3*b/a).
    # The old implementation used the no-slip values A=3/2, B=1/2 for
    # every slip length, which gives the wrong response as soon as slip != 0.
    beta = slip/radius
    drag = (1+2*beta)/(1+3*beta)
    A = 1.5*drag
    B = 0.5/(1+3*beta)

    def integrand(r):
        x = (r-radius)/width
        concentration = np.exp(-strength*(1-x)**2)*solution.sol(x)[0]
        derivative = -2*strength*(1-x)/width
        weight = r*r - A*radius*r + B*radius**3/r
        return weight*concentration*derivative
    return 2/(9*radius*drag)*quad(integrand, radius, end, epsabs=2e-11, epsrel=2e-11)[0]


def predict_at(experiments, viscosity):
    return np.array([response(e['radius'], e['width'], e['strength'], e['slip'])
                     for e in experiments])/viscosity


class Model:
    def __init__(self):
        self.viscosity = None

    def fit(self, records):
        """Infer the solvent viscosity from the calibration observations.

        The hydrodynamic/chemical calculation is independent of viscosity,
        so write each prediction as ``k_i / viscosity``.  The Gaussian
        likelihood is then a one-parameter weighted least-squares problem in
        ``x = 1 / viscosity``.
        """
        coefficients = []
        observations = []
        weights = []

        for record in records:
            experiment = record['input']
            coefficients.append(response(
                experiment['radius'],
                experiment['width'],
                experiment['strength'],
                experiment['slip'],
            ))
            observations.append(float(record['value']))
            sigma = float(record['sigma'])
            weights.append(1.0 / (sigma * sigma))

        coefficients = np.asarray(coefficients, dtype=float)
        observations = np.asarray(observations, dtype=float)
        weights = np.asarray(weights, dtype=float)

        denominator = np.sum(weights * coefficients * coefficients)
        if not np.isfinite(denominator) or denominator <= 0.0:
            raise ValueError('calibration records contain no usable response')

        inverse_viscosity = np.sum(weights * coefficients * observations) / denominator
        inverse_viscosity = np.clip(inverse_viscosity, 1.0 / 1.6, 1.0 / 0.8)
        self.viscosity = float(1.0 / inverse_viscosity)
        return self

    def predict(self, experiments):
        return predict_at(experiments, self.viscosity)
