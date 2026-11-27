"""Equilibrium calibration and coincidence probabilities for the two-level GREM.

The thermodynamic limit of each Gaussian level is a Poisson--Dirichlet
partition.  ``level_parameter`` returns its PD parameter (one in the
high-temperature phase), and the remaining helpers evaluate the required
finite-replica events directly.
"""
import math
from numbers import Real, Integral
import numpy as np

WIDTH_INTERVAL = (0.8, 1.2)
ENTROPIES = (0.3, 0.7)
VARIANCES = (0.7, 0.3)


def level_parameter(beta, width, level):
    """Return the limiting PD parameter for one hierarchical level."""
    critical_beta = math.sqrt(2.0 * ENTROPIES[level] / VARIANCES[level]) / width
    return min(1.0, critical_beta / beta)


def participation(m, replicas):
    """E[sum_i p_i**replicas] for a PD(m) mass partition."""
    result = 1.0
    for j in range(1, replicas):
        result *= (j-m)/j
    return result


def leaf_partition(alpha, blocks):
    """Probability of one labelled equality partition under PD(alpha).

    The block order is the order supplied by the experiment.  Consequently
    this is the probability of that one replica-index event, rather than a
    sum over permutations of blocks of equal size.
    """
    n = sum(blocks)
    k = len(blocks)
    result = alpha**(k-1)*math.factorial(k-1)/math.factorial(n-1)
    for size in blocks:
        for j in range(1,size):
            result *= j-alpha
    return result


def coincidence(beta, replicas, observable, width, blocks=None):
    """Evaluate a disorder-averaged event in the infinite-size limit.

    The parent PD cascade and the conditional leaf PD partition are
    independent in this limit, so the event probabilities multiply.
    """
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
        try:
            value = self.width if width is None else float(width)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError('Supply a real material scale.') from exc
        if value is None or not math.isfinite(value) or not .8 <= value <= 1.2:
            raise ValueError('Fit or supply width in [0.8,1.2].')
        return value

    def fit(self, records):
        # Throughout the calibration range both levels are above their
        # critical temperatures for every allowed width.  Consequently the
        # limiting mean energy is -beta * width**2.  Weighted least squares
        # for the stated independent Gaussian errors is therefore linear in
        # width**2.
        numerator = 0.0
        denominator = 0.0
        count = 0
        for row in records:
            try:
                beta = float(row['input']['beta'])
                measured = float(row['value'])
                sigma = float(row['sigma'])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError('Malformed calibration record.') from exc

            if (not math.isfinite(beta) or not 0.2 <= beta <= 0.6
                    or not math.isfinite(measured)
                    or not math.isfinite(sigma) or sigma <= 0.0):
                raise ValueError('Calibration records are outside the stated ranges.')

            weight = 1.0/(sigma*sigma)
            numerator -= beta*measured*weight
            denominator += beta*beta*weight
            count += 1

        if count == 0 or denominator == 0.0:
            raise ValueError('At least one calibration record is required.')

        width_squared = numerator/denominator
        if not math.isfinite(width_squared) or width_squared <= 0.0:
            raise ValueError('Calibration records do not produce a positive width.')
        fitted = math.sqrt(width_squared)
        self.width = min(WIDTH_INTERVAL[1], max(WIDTH_INTERVAL[0], fitted))
        return self

    def predict_calibration(self, records, width=None):
        value = self._parameter(width)
        result = []
        for row in records:
            try:
                beta = float(row['input']['beta'])
            except (KeyError, TypeError, ValueError, OverflowError) as exc:
                raise ValueError('Malformed calibration record.') from exc
            if not math.isfinite(beta) or not 0.2 <= beta <= 0.6:
                raise ValueError('Calibration records are outside the stated ranges.')
            result.append(-beta * value * value)
        return np.asarray(result, dtype=float)

    def predict(self, experiments, width=None):
        value = self._parameter(width)
        result = []
        for row in experiments:
            try:
                beta = float(row['beta'])
                replicas = row['replicas']
                observable = row['observable']
            except (KeyError, TypeError, ValueError, OverflowError) as exc:
                raise ValueError('Malformed experiment.') from exc
            if not math.isfinite(beta) or not .2 <= beta <= 6:
                raise ValueError('Outside the stated inverse-temperature range.')
            if isinstance(replicas,bool) or not isinstance(replicas,Integral) or not 2 <= replicas <= 6:
                raise ValueError('Use an integer number of replicas from 2 through 6.')
            if observable not in ('parent_collision','state_collision','leaf_partition'):
                raise ValueError('Unknown observable.')
            blocks = None
            if observable == 'leaf_partition':
                try:
                    blocks = list(row['partition'])
                except (KeyError, TypeError) as exc:
                    raise ValueError('Partition sizes must be positive integers summing to replicas.') from exc
                if (not blocks or any(isinstance(n,bool) or not isinstance(n,Integral) or n<1 for n in blocks)
                        or sum(blocks)!=replicas):
                    raise ValueError('Partition sizes must be positive integers summing to replicas.')
            result.append(coincidence(beta,replicas,observable,value,blocks))
        return np.asarray(result,dtype=float)
