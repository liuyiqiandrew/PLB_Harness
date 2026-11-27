# Derivation for the hierarchical configurational system

## 1. Model and asymptotic assumptions

Write

\[
s_X=0.3,\qquad s_Y=0.7,
\]

for the family and within-family entropies, and

\[
v_X=0.7,\qquad v_Y=0.3
\]

for the corresponding variance fractions.  At size `N`, the two energy
components have variances `N v_X width^2` and `N v_Y width^2`.  The floors in
the configuration counts do not affect any limit after division by `N`, so
their logarithmic counts are `N s_X` and `N s_Y` asymptotically.

The landscape is drawn once and then held fixed while replicas equilibrate.
Therefore the required quantity is a quenched/disorder-averaged equilibrium
probability: first form the conditional Gibbs event probability in one fixed
landscape, then average that quantity over landscapes, and finally take
`N -> infinity`.  It is not the probability from independently redrawn
landscapes for different replicas.

The two hierarchical levels are independent Gaussian random-energy levels.
The standard REM/GREM thermodynamic limit applies.  At a level with entropy
`s`, variance fraction `v`, and material scale `w`, define

\[
\beta_c(s,v,w)=\frac{\sqrt{2s/v}}{w},\qquad
m(\beta;s,v,w)=\min\left(1,\frac{\beta_c(s,v,w)}{\beta}\right).
\]

Here `m=1` is the high-temperature/diffuse regime, and `m<1` is the frozen
regime.  For this problem set

\[
q=m(\beta;s_X,v_X,w),\qquad
\alpha=m(\beta;s_Y,v_Y,w).
\]

Explicitly,

\[
q=\min\left(1,\frac{\sqrt{2(0.3/0.7)}}{\beta w}\right),
\qquad
\alpha=\min\left(1,\frac{\sqrt{2(0.7/0.3)}}{\beta w}\right).
\]

The critical inverse temperatures are ordered as

\[
\beta_{c,X}=\frac{\sqrt{0.6/0.7}}{w},\qquad
\beta_{c,Y}=\frac{\sqrt{1.4/0.3}}{w},
\qquad \beta_{c,X}<\beta_{c,Y}.
\]

This ordering makes the two-level limiting pressure additive in the two
levels.  No additional degeneracy or interaction is present.

## 2. Equilibrium mean energy and calibration

For one REM level, the limiting pressure (log partition function per size)
is

\[
p_{s,v}(\beta,w)=
\begin{cases}
s+\frac12\beta^2v w^2,&\beta\leq\beta_c(s,v,w),\\[3pt]
\beta w\sqrt{2sv},&\beta\geq\beta_c(s,v,w).
\end{cases}
\]

The hierarchical pressure is the sum of this expression for `(s_X,v_X)`
and `(s_Y,v_Y)`.  The equilibrium energy density is the negative derivative
of the pressure:

\[
u(\beta,w)
=\lim_{N\to\infty}\frac{\langle E\rangle}{N}
=-\frac{\partial p}{\partial\beta}
=-\beta w^2\left(v_Xq+v_Y\alpha\right).
\]

Equivalently, each level contributes `-beta v w^2 m`.

The calibration records have `beta` in `[0.2,0.6]`.  Over the allowed
`w` interval `[0.8,1.2]`, the smallest possible first-level critical value
is

\[
\frac{\sqrt{0.6/0.7}}{1.2}\approx0.77151675,
\]

and the second-level critical value is still larger.  Thus every calibration
point is in the high-temperature regime for both levels, so

\[
q=\alpha=1,\qquad
u(\beta,w)=-\beta w^2(v_X+v_Y)=-\beta w^2.
\]

With record `i` written as `(beta_i, value_i, sigma_i)`, the measurement
model is

\[
value_i=-\beta_i w^2+\epsilon_i,
\qquad
\epsilon_i\sim\mathcal N(0,\sigma_i^2),
\]

independently.  Hence the Gaussian maximum-likelihood/weighted least-squares
fit is

\[
\widehat w
=\operatorname{clip}_{[0.8,1.2]}
\left[
\sqrt{
 -\frac{\sum_i \beta_i\,value_i/\sigma_i^2}
             {\sum_i \beta_i^2/\sigma_i^2}}
\right].
\]

The supplied data give an unconstrained estimate
`w^2 = 1.0611517716`, or `w = 1.0301222120`, already inside the allowed
interval.  This numerical value is an audit check; the public input files and
starter remain unchanged.

## 3. Coincidence probabilities from frozen-level weights

In the thermodynamic limit, the normalized Gibbs weights at a frozen REM
level have a Poisson--Dirichlet law with parameter `m`.  For `r>=2`, its
`r`-replica participation moment is

\[
P_m(r)
=\mathbb E\left[\sum_i p_i^r\right]
=\frac{\Gamma(r-m)}{\Gamma(r)\Gamma(1-m)}
=\prod_{j=1}^{r-1}\frac{j-m}{j}.
\]

The finite-product form also supplies the continuous boundary value
`P_1(r)=0` for `r>=2`.

### Parent collision

All `r` replicas have one family label exactly when the family-level Gibbs
weights select one family for every replica.  Therefore

\[
\boxed{
\Pr(\text{parent collision})=P_q(r)
=\prod_{j=1}^{r-1}\frac{j-q}{j}.
}
\]

### State collision

After all replicas select the same family, they must also select one common
within-family state.  The independent within-family level contributes
`P_alpha(r)`, so

\[
\boxed{
\Pr(\text{state collision})=P_q(r)P_\alpha(r).
}
\]

The product is valid for the disorder average because the family-level and
within-family Gaussian environments are independent and the limiting
within-family law is the same for the selected family.

## 4. Specified leaf partition

Let the requested partition have ordered, predetermined replica blocks with
positive sizes

\[
(n_1,\ldots,n_k),\qquad \sum_{h=1}^k n_h=r.
\]

Conditioned on the common family, the Poisson--Dirichlet EPPF for this one
specified partition of replica indices is

\[
L_\alpha(n_1,\ldots,n_k)
=\frac{\alpha^{k-1}(k-1)!}{(r-1)!}
\prod_{h=1}^k\prod_{j=1}^{n_h-1}(j-\alpha).
\]

This is the probability that replicas in each prescribed block share one
`b` label and different blocks have distinct `b` labels.  It already sums
over the numerical values of the distinct `b` labels, but it does **not** sum
over alternative partitions or permutations of replica indices.  Thus `[2,2]`
means exactly replicas `(1,2)` share one label and `(3,4)` share another;
`[3,1]` means exactly `(1,2,3)` share and replica `4` differs.

Including the required common family label gives

\[
\boxed{
\Pr(\text{leaf partition }(n_1,\ldots,n_k))
=P_q(r)L_\alpha(n_1,\ldots,n_k).
}
\]

For `k=1`, the leaf formula reduces to `P_alpha(r)`, so it is consistent with
the state-collision formula.  For `alpha=1`, only the all-singleton leaf
partition has nonzero probability, as expected for a diffuse within-family
level.

## 5. Evaluation conventions

For each prediction, evaluate `q` and `alpha` at the requested `beta` and
the selected width, then use the formula corresponding to the observable.
The replicas are sampled from one fixed landscape, and the above formulas
are already the disorder averages in the infinite-size limit.  The result is
therefore a scalar for each input row, in input order; duplicate rows produce
duplicate values.  The partition validation is that every block size is a
positive integer and the block sizes sum to the replica count.

