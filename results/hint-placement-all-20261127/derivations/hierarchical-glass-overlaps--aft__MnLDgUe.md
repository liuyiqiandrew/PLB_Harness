# Derivation of the calibration and coincidence predictions

## 1. Model and thermodynamic assumptions

Write the family and within-family entropy densities as

\[
s_0=0.3,\qquad s_1=0.7,
\]

and the corresponding Gaussian variance densities as

\[
v_0=0.7,\qquad v_1=0.3.
\]

At material scale (width) \(w>0\), the level increments have variances
\(Nv_\ell w^2\). The number of choices at level \(\ell\) is asymptotically
\(\exp(Ns_\ell)\); the floor in the finite-size counts does not affect the
\(N\to\infty\) limits.

The required limits use the following assumptions from the stated model:

- the Gaussian landscapes are drawn once, and all replicas use the same
  realization;
- the disorder average is taken after forming the within-sample Gibbs event
  probability;
- the thermodynamic limit is taken after that disorder average;
- there are no degeneracy or interaction factors beyond the two hierarchical
  Gaussian increments;
- the two levels have independent disorder, and their limiting Gibbs-weight
  cascades factor at the level needed below.

The last point gives the usual two-level Gaussian random-energy (GREM)
limit. It is also why a coincidence is not computed by independently
redrawing a landscape for each replica.

## 2. Level thermodynamics

For one Gaussian level with entropy density \(s\), variance density \(v\),
and scale \(w\), the limiting log-partition pressure is

\[
\phi(\beta;s,v,w)=
\begin{cases}
s+\frac12\beta^2vw^2,& \beta\leq\beta_c,\\[3pt]
\beta w\sqrt{2vs},& \beta\geq\beta_c,
\end{cases}
\qquad
\beta_c=\frac{\sqrt{2s/v}}{w}.
\]

The first branch is the annealed/high-temperature branch. The second is
set by the lowest extensive Gaussian energies and is the frozen/low-
temperature branch. Equivalently define the level Parisi/participation
parameter

\[
m(\beta;s,v,w)=\min\left(1,\frac{\beta_c}{\beta}\right).
\]

For the family (parent) level and the within-family (leaf) level, respectively,

\[
q(\beta,w)=\min\left(1,
 \frac{\sqrt{2(0.3/0.7)}}{\beta w}\right),
\]

\[
\alpha(\beta,w)=\min\left(1,
 \frac{\sqrt{2(0.7/0.3)}}{\beta w}\right).
\]

Thus the unscaled critical-temperature coefficients are
\(\sqrt{2(0.3/0.7)}\approx0.9258201\) and
\(\sqrt{2(0.7/0.3)}\approx2.1602469\). A level with \(m=1\) has no
nonzero finite-replica collision in the infinite-size limit; this is
consistent with the formulas below.

The total limiting pressure is the sum of the two level pressures. Hence
the limiting mean energy per size is

\[
e(\beta,w)=-\frac{\partial}{\partial\beta}
\bigl[\phi(\beta;s_0,v_0,w)+\phi(\beta;s_1,v_1,w)\bigr]
=-\beta w^2\bigl[0.7q(\beta,w)+0.3\alpha(\beta,w)\bigr].
\]

For the calibration interval \(0.2\leq\beta\leq0.6\) and every allowed
\(w\in[0.8,1.2]\), both levels are high temperature: even the smallest
critical inverse temperature is at least
\(0.9258201/1.2\approx0.7715\). Therefore

\[
\boxed{e_{\rm cal}(\beta,w)=-\beta w^2.}
\]

## 3. Width fit from calibration

Let \(y_i\) be a calibration value, \(\beta_i\) its input inverse
temperature, and \(\sigma_i\) its stated measurement standard deviation.
The independent Gaussian error model makes the weighted least-squares
objective

\[
\chi^2(\theta)=
\sum_i\frac{(-\beta_i\theta-y_i)^2}{\sigma_i^2},
\qquad \theta=w^2.
\]

The unconstrained minimizer is

\[
\widehat\theta_{\rm unconstrained}
=-\frac{\sum_i\beta_i y_i/\sigma_i^2}
        {\sum_i\beta_i^2/\sigma_i^2}.
\]

The physical width constraint is imposed as
\(\theta\in[0.8^2,1.2^2]\), equivalently by projecting the unconstrained
\(\widehat\theta\) onto \([0.64,1.44]\), then taking the positive square
root. Applying this to the 192 records gives

\[
\widehat\theta=1.061151771564455,
\qquad
\boxed{\widehat w=1.030122211955676},
\]

which is inside the allowed interval. The fitted calibration residual has
\(\chi^2/192\approx1.0439\), consistent with the supplied error scale.

## 4. Disorder-averaged replica coincidences

In the frozen part of a Gaussian level, the normalized Gibbs weights have
the Poisson--Dirichlet law \(\mathrm{PD}(m,0)\). For \(r\geq2\), the
probability that \(r\) replicas from that level select one common label,
after disorder averaging, is

\[
C_m(r)=\mathbb E\left[\sum_i p_i^r\right]
=\frac{\Gamma(r-m)}{\Gamma(r)\Gamma(1-m)}
=\prod_{j=1}^{r-1}\frac{j-m}{j}.
\]

For the parent event, all replicas must share the family label, so

\[
\boxed{P_{\rm parent}(\beta,r)=C_{q(\beta,w)}(r).}
\]

For the state event, they must additionally share one common within-family
label. Conditional on the common family, the leaf cascade has parameter
\(\alpha\), giving

\[
\boxed{P_{\rm state}(\beta,r)=
C_{q(\beta,w)}(r)C_{\alpha(\beta,w)}(r).}
\]

## 5. A specified leaf partition

Let the requested consecutive replica blocks have positive sizes
\(n_1,\ldots,n_k\), with \(n_1+\cdots+n_k=r\). The event fixes one
specific partition of the replica indices: replicas in each block share a
leaf label, and labels belonging to different blocks are distinct. It is
not multiplied by the number of permutations of blocks or replica indices.

For \(\mathrm{PD}(\alpha,0)\), the EPPF of this one specified partition is

\[
L_\alpha(n_1,\ldots,n_k)
=\frac{\alpha^{k-1}(k-1)!}{(r-1)!}
  \prod_{i=1}^k\prod_{j=1}^{n_i-1}(j-\alpha).
\]

The common-family condition remains part of the event, so the requested
joint probability is

\[
\boxed{P_{\rm leaf}(\beta,r;n_1,\ldots,n_k)=
C_{q(\beta,w)}(r)L_{\alpha(\beta,w)}(n_1,\ldots,n_k).}
\]

For \(k=1\), this reduces to the state-collision formula. For example,
[2,2] is the single event with replica pairs (1,2) and (3,4) sharing
distinct leaf labels, and uses
\(L_\alpha(2,2)=\alpha(1-\alpha)^2/6\); no factor for the other pairings
is included.

## 6. Prediction-domain conventions

The formulas apply for the stated \(0.2\leq\beta\leq6\) and integer
\(2\leq r\leq6\), with the partition sizes positive integers summing to
\(r\). The same fitted width is used for every requested experiment,
unless a valid explicit width is supplied for that call. Each output is
the disorder-averaged infinite-size probability above, preserving input
order; an empty iterable therefore produces an empty one-dimensional
finite array when a width is available.
