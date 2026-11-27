# Derivation of the tagged-particle covariance prediction

## 1. Model and notation

Let the initial number density be `rho` (the input field `density`) and let the
particle initially at the origin be the tagged particle. Write its position as
`X(t)`. The ordered particle coordinates satisfy

\[
 x_j(t) \leq x_{j+1}(t), \qquad x_j(0)=j/\rho,
\]

and each unconstrained particle has Brownian variance

\[
 \operatorname{Var}[Y_j(t)-Y_j(0)] = 2Dt.
\]

The reflecting collision condition means that particles exchange labels when
viewed as independent Brownian paths, or equivalently that the ordered process
can be obtained by sorting independent Brownian motions. Thus collisions do
not create an additional interaction scale or an additional parameter.

The initial lattice is deterministic. In particular, there is no equilibrium
or Poisson number fluctuation in the initial condition; this matters for the
prefactor of the tagged-particle fluctuations.

## 2. Long-time label/current relation

Consider independent Brownian paths started at the lattice points
`z_j=j/rho`, and define the signed net number that has crossed the origin by

\[
 J(t)=\sum_j \left(\mathbf 1\{Y_j(t)>0\}
                    -\mathbf 1\{z_j>0\}\right).
\]

The infinite sum is well-defined in the fluctuation sense: only particles in a
diffusive window of width `O(sqrt(D t))` contribute appreciably. Conservation
of particle order says that a positive excess of particles to the right must be
balanced by a displacement of the tagged label. At long times, the local
particle spacing is `1/rho`, so, to the leading `t^(1/4)` fluctuation order,

\[
 X(t) = -\frac{J(t)}{\rho} + o_{L^2}(t^{1/4}).
\]

The sign is immaterial for the covariance. Corrections from the finite local
spacing and from the tag's own microscopic path are lower order than the
single-file fluctuation in the requested `sqrt(lambda)` scaling.

## 3. Current covariance

For one independent Brownian path started at `z`, define

\[
 p_t(z)=\Pr(Y(t)>0\mid Y(0)=z)
       =\Phi\!\left(\frac{z}{\sqrt{2Dt}}\right),
\]

where `Phi` is the standard normal CDF. Independence of different paths and
the lattice-to-continuum limit give, for large times,

\[
 \operatorname{Cov}(J(t),J(s))
 = \rho\int_{-\infty}^{\infty}
   \left[\Pr(Y(t)>0,Y(s)>0\mid Y(0)=z)-p_t(z)p_s(z)\right] dz
   + o(\sqrt{t}+\sqrt{s}).
\]

The Gaussian integral evaluates to

\[
 \operatorname{Cov}(J(t),J(s))
 = \rho\sqrt{\frac{D}{2\pi}}
   \left(\sqrt{t}+\sqrt{s}-\sqrt{|t-s|}\right)
   + o(\sqrt{t}+\sqrt{s}).
\]

For `t=s`, this gives

\[
 \operatorname{Var}(J(t))=\rho\sqrt{\frac{2Dt}{\pi}}+o(\sqrt t),
\]

which is the deterministic-lattice (rather than Poisson-initialized) single-
file prefactor.

Using `X=-J/rho` at leading order therefore gives

\[
 \operatorname{Cov}(X(t),X(s))
 = \frac{1}{\rho}\sqrt{\frac{D}{2\pi}}
   \left(\sqrt{t}+\sqrt{s}-\sqrt{|t-s|}\right)
   + o(\sqrt{t}+\sqrt{s}).
\]

## 4. Requested scaled limit and prediction equation

Set `t=lambda*time_a` and `s=lambda*time_b`. Since every square root gains a
factor `sqrt(lambda)`, the requested coefficient is

\[
 f(D,\rho,a,b)
 = \frac{\sqrt{D/(2\pi)}}{\rho}
   \left(\sqrt a+\sqrt b-\sqrt{|a-b|}\right).
\]

Here `a=time_a` and `b=time_b` are the numerical times in `T0`; `rho` is in
`1/L0`, and `D` is in `L0^2/T0`. Consequently `f` has units `L0^2`, as
required. It is symmetric in the two time inputs and is finite for all
allowed positive inputs, including `a=b`.

The assumptions used by this equation are:

1. An infinite line and an infinite particle file are taken before the
   long-time limit, so boundary and finite-size effects are absent.
2. All particles have the same diffusivity `D`; their thermal noises are
   independent.
3. Collisions are perfectly reflecting and there are no forces, exchanges,
   hydrodynamic couplings, or other interactions.
4. The initial positions are exactly the deterministic lattice `j/rho` in
   every shot, with the marked particle at the origin.
5. The detector follows the marked particle without adding measurement noise
   or force; the only calibration noise is the stated additive Gaussian error.

## 5. Inferring the common diffusivity from calibration records

Define the known design factor

\[
 a_i=\frac{\sqrt{t_{a,i}}+\sqrt{t_{b,i}}
              -\sqrt{|t_{a,i}-t_{b,i}|}}
             {\rho_i\sqrt{2\pi}},
 \qquad q=\sqrt D.
\]

Then each calibration value obeys the linear-in-`q` observation model

\[
 y_i=a_iq+\epsilon_i,
 \qquad \epsilon_i\sim N(0,\sigma_i^2),
\]

with one shared `q` across all records and `D` restricted to `[0.8,1.2]`.
The Gaussian maximum-likelihood / weighted least-squares estimate is

\[
 \hat q
 =\frac{\sum_i a_i y_i/\sigma_i^2}
        {\sum_i a_i^2/\sigma_i^2},
 \qquad
 \hat D=\operatorname{clip}(\hat q^2,0.8,1.2).
\]

With the supplied calibration data and `sigma=0.002` for every record, this
calculation gives approximately

\[
 \hat q=0.97465246, \qquad \hat D=0.94994742.
\]

Predictions for a new experiment use `f(hat D, density, time_a, time_b)` in
the input order. The public API and the input records do not require any
finite-`lambda` simulation: the formula above is already the limiting
coefficient requested by the task.
