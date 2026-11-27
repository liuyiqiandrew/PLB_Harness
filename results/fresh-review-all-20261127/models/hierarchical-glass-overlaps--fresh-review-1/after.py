"""Equilibrium calibration and configuration coincidences.

The thermodynamic limit of this two-level Gaussian system is a two-level
Poisson--Dirichlet cascade.  The family and within-family cascade parameters
are respectively ``q`` and ``alpha`` below.  Keeping the calculation in
terms of these parameters avoids trying to enumerate the exponentially many
configurations.
"""
import math
from numbers import Real, Integral
import numpy as np

WIDTH_INTERVAL = (0.8, 1.2)
ENTROPIES = (0.3, 0.7)
VARIANCES = (0.7, 0.3)


def level_parameter(beta, width, level):
    """Return the Poisson--Dirichlet parameter for one hierarchy level."""
    critical = math.sqrt(2*ENTROPIES[level]/VARIANCES[level])/width
    return min(1.0, critical/beta)


def participation(m, replicas):
    """E[sum_i p_i**replicas] for PD(m, 0) weights."""
    result = 1.0
    for j in range(1, replicas):
        result *= (j-m)/j
    return result


def leaf_partition(alpha, blocks):
    """Probability of one specified set partition under PD(alpha, 0).

    ``blocks`` describes the consecutive, labelled replica blocks.  The
    EPPF is therefore used once, without multiplying by permutations of the
    blocks or of the replica indices.
    """
    n = sum(blocks)
    k = len(blocks)
    result = alpha**(k-1)*math.factorial(k-1)/math.factorial(n-1)
    for size in blocks:
        for j in range(1,size):
            result *= j-alpha
    return result


def coincidence(beta, replicas, observable, width, blocks=None):
    """Compute a disorder-averaged coincidence in the infinite-size limit."""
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

        In the calibration range both hierarchical levels are in their
        high-temperature branches, so the limiting mean energy is
        ``-beta * width**2``.  Fitting theta = width**2 is therefore a
        one-parameter weighted linear regression through the origin.
        """
        beta_values = []
        measured_values = []
        weights = []

        for row in records:
            try:
                beta = row['input']['beta']
                measured = row['value']
                sigma = row['sigma']
            except (KeyError, TypeError):
                raise ValueError('Calibration records must contain input.beta, value, and sigma.')

            if (isinstance(beta, bool) or not isinstance(beta, Real)
                    or isinstance(measured, bool) or not isinstance(measured, Real)
                    or isinstance(sigma, bool) or not isinstance(sigma, Real)):
                raise ValueError('Calibration fields must be real numbers.')
            beta = float(beta)
            measured = float(measured)
            sigma = float(sigma)
            if not math.isfinite(beta) or not 0.2 <= beta <= 0.6:
                raise ValueError('Calibration beta must be in [0.2,0.6].')
            if not math.isfinite(measured):
                raise ValueError('Calibration values must be finite.')
            if not math.isfinite(sigma) or sigma <= 0:
                raise ValueError('Calibration sigma must be positive and finite.')
            beta_values.append(beta)
            measured_values.append(measured)
            weights.append(1.0/(sigma*sigma))

        if not beta_values:
            raise ValueError('At least one calibration record is required.')

        numerator = math.fsum(beta*y*w for beta, y, w in
                              zip(beta_values, measured_values, weights))
        denominator = math.fsum(beta*beta*w for beta, w in
                                zip(beta_values, weights))
        theta = -numerator/denominator
        theta = min(WIDTH_INTERVAL[1]**2, max(WIDTH_INTERVAL[0]**2, theta))
        self.width = math.sqrt(theta)
        return self

    @staticmethod
    def _calibration_mean(beta, width):
        """Quenched equilibrium mean energy per size in the calibration range."""
        # Both levels are on their high-temperature branches for beta <= .6
        # throughout the allowed width interval.  The two variance fractions
        # add to one, hence e/N = -beta * width**2.
        return -beta * width * width

    def predict_calibration(self, records, width=None):
        value = self._parameter(width)
        result = []
        for row in records:
            beta = row['input']['beta']
            if isinstance(beta, bool) or not isinstance(beta, Real):
                raise ValueError('Calibration beta must be real.')
            beta = float(beta)
            if not math.isfinite(beta) or not 0.2 <= beta <= 0.6:
                raise ValueError('Calibration beta must be in [0.2,0.6].')
            result.append(self._calibration_mean(beta, value))
        return np.asarray(result, dtype=float)

    def predict(self, experiments, width=None):
        value = self._parameter(width)
        result = []
        for row in experiments:
            try:
                beta = row['beta']
                replicas = row['replicas']
                observable = row['observable']
            except (KeyError, TypeError):
                raise ValueError('Experiments must contain beta, replicas, and observable.')
            if (isinstance(beta, bool) or not isinstance(beta, Real)):
                raise ValueError('Experiment beta must be real.')
            beta = float(beta)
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
                except (KeyError, TypeError):
                    raise ValueError('Leaf-partition experiments require partition sizes.')
                if (not blocks or any(isinstance(n,bool) or not isinstance(n,Integral) or n<1 for n in blocks)
                        or sum(blocks)!=replicas):
                    raise ValueError('Partition sizes must be positive integers summing to replicas.')
            result.append(coincidence(beta,replicas,observable,value,blocks))
        return np.asarray(result,dtype=float)
