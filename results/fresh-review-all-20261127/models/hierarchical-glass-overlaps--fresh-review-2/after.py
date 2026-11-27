"""Equilibrium calibration and configuration coincidences.

The two Gaussian levels form a two-level GREM.  In the infinite-size limit
each frozen level has Poisson--Dirichlet weights.  The only parameter needed
by the Poisson--Dirichlet laws is its reduced inverse temperature
``m = beta_c / beta`` (with ``m=1`` in the unfrozen phase).
"""
import math
from numbers import Real, Integral
import numpy as np

WIDTH_INTERVAL = (0.8, 1.2)
ENTROPIES = (0.3, 0.7)
VARIANCES = (0.7, 0.3)


def level_parameter(beta, width, level):
    """Return the Poisson--Dirichlet parameter for one energy level."""
    critical = math.sqrt(2*ENTROPIES[level]/VARIANCES[level])/width
    return min(1.0, critical/beta)


def participation(m, replicas):
    """Disorder averaged probability that all replicas share one PD atom."""
    result = 1.0
    for j in range(1, replicas):
        result *= (j-m)/j
    return result


def leaf_partition(alpha, blocks):
    """PD(alpha, 0) EPPF for one particular labelled partition.

    The blocks describe fixed replica-index blocks.  Consequently this is
    one EPPF term, rather than the sum over permutations of equal-sized
    blocks.
    """
    n = sum(blocks)
    k = len(blocks)
    result = alpha**(k-1)*math.factorial(k-1)/math.factorial(n-1)
    for size in blocks:
        for j in range(1,size):
            result *= j-alpha
    return result


def coincidence(beta, replicas, observable, width, blocks=None):
    """Evaluate a disorder-averaged coincidence in the N -> infinity limit."""
    q = level_parameter(beta,width,0)
    alpha = level_parameter(beta,width,1)
    parent = participation(q,replicas)
    if observable == 'parent_collision':
        return parent
    if observable == 'state_collision':
        return parent*participation(alpha,replicas)
    return parent*leaf_partition(alpha,blocks)


class Model:
    def __init__(self):
        self.width = None

    def _parameter(self, width):
        if width is not None and (isinstance(width,bool) or not isinstance(width,Real)):
            raise ValueError('Supply a real material scale.')
        value = self.width if width is None else float(width)
        if value is None or not math.isfinite(value) or not .8 <= value <= 1.2:
            raise ValueError('Fit or supply width in [0.8,1.2].')
        return value

    def fit(self, records):
        """Fit the material width by weighted least squares.

        Every calibration beta is below both level transition temperatures,
        so differentiation of the high-temperature free energy gives

            E[E]/N = -beta * width**2.

        Fitting ``x = width**2`` makes the Gaussian-error likelihood a
        one-parameter weighted regression through the origin.  The fitted
        value is constrained to the material interval from the specification.
        """
        numerator = 0.0
        denominator = 0.0
        count = 0
        for row in records:
            beta = float(row['input']['beta'])
            measured = float(row['value'])
            sigma = float(row['sigma'])
            if (not math.isfinite(beta) or not math.isfinite(measured)
                    or not math.isfinite(sigma) or sigma <= 0.0):
                raise ValueError('Calibration records must contain finite values and positive sigmas.')
            weight = 1.0/(sigma*sigma)
            numerator += beta*(-measured)*weight
            denominator += beta*beta*weight
            count += 1

        if count == 0 or denominator == 0.0:
            raise ValueError('At least one informative calibration record is required.')

        lower, upper = WIDTH_INTERVAL
        x = numerator/denominator
        x = min(upper*upper, max(lower*lower, x))
        self.width = math.sqrt(x)
        return self

    def predict_calibration(self, records, width=None):
        """Return limiting mean energies in the input order."""
        value = self._parameter(width)
        result = []
        for row in records:
            beta = float(row['input']['beta'])
            if not math.isfinite(beta):
                raise ValueError('Calibration betas must be finite.')
            result.append(-beta*value*value)
        return np.asarray(result,dtype=float)

    def predict(self, experiments, width=None):
        """Return coincidence probabilities in the input order."""
        value = self._parameter(width)
        result = []
        for row in experiments:
            beta = float(row['beta'])
            replicas = row['replicas']
            observable = row['observable']
            if not math.isfinite(beta) or not .2 <= beta <= 6:
                raise ValueError('Outside the stated inverse-temperature range.')
            if isinstance(replicas,bool) or not isinstance(replicas,Integral) or not 2 <= replicas <= 6:
                raise ValueError('Use an integer number of replicas from 2 through 6.')
            if observable not in ('parent_collision','state_collision','leaf_partition'):
                raise ValueError('Unknown observable.')
            blocks = None
            if observable == 'leaf_partition':
                blocks = list(row['partition'])
                if (not blocks or any(isinstance(n,bool) or not isinstance(n,Integral) or n<1 for n in blocks)
                        or sum(blocks)!=replicas):
                    raise ValueError('Partition sizes must be positive integers summing to replicas.')
            probability = coincidence(beta,replicas,observable,value,blocks)
            # The closed forms are non-negative and at most one.  Clamping
            # only protects the API from a possible last-bit roundoff at a
            # phase boundary; it does not alter the limiting formulas.
            result.append(min(1.0, max(0.0, float(probability))))
        return np.asarray(result,dtype=float)
