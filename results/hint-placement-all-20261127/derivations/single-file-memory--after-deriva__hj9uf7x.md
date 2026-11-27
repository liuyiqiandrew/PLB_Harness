# Derivation of the limiting tagged-particle covariance

## 1. Model and scale

Let \(\rho\) denote density. Particle \(j\) starts at

\[
    x_j(0)=j/\rho,\qquad j\in\mathbb Z,
\]

and an isolated particle has Brownian increment \(B_j(t)\) with

\[
    \mathbb E[B_j(t)]=0,
    \qquad \operatorname{Cov}(B_j(t),B_j(s))=2D\min(t,s).
\]

The increments for different \(j\) are independent. The hard-core file is
equivalent, for positional observables, to sorting the independent free
trajectories

\[
    Y_j(t)=j/\rho+B_j(t)
\]

at each time (the one-dimensional no-passing/Jepsen mapping). The marked
particle is the trajectory of rank zero in this sorted collection.

The requested limit is taken after constructing the infinite file:

\[
 K(D,\rho,t_a,t_b)
 =\lim_{\lambda\to\infty}
   \frac{\operatorname{Cov}[X(\lambda t_a),X(\lambda t_b)]}{\sqrt\lambda}.
\]

Here \(D\) has units \(L0^2/T0\), \(\rho\) has units \(1/L0\), and
\(t_a,t_b\) have units \(T0\), so \(K\) has units \(L0^2\).

## 2. Reduction to crossing-number fluctuations

Let \(Q(t)\) be the net number of free trajectories crossing the origin from
left to right by time \(t\), represented by their side at time \(t\):

\[
 Q(t)=\sum_{j<0}{\bf1}\{Y_j(t)>0\}
      -\sum_{j>0}{\bf1}\{Y_j(t)<0\}.
\]

The \(j=0\) term can be included using either side convention; it changes the
count by only an \(O(1)\) random variable and therefore does not contribute to
the \(\sqrt\lambda\) coefficient.

Conservation of rank gives the leading relation

\[
    X(t)=\frac{Q(t)}{\rho}+o_{\mathrm{cov}}(t^{1/4}).
\]

Equivalently, the change in the number of free trajectories to the left of
the origin is compensated by moving the rank-zero position through a local
density \(\rho\). The tagged displacement is \(O(t^{1/4})\), while the
neglected local-counting corrections are lower order for a covariance of
order \(\sqrt t\).

For a particle initially at distance \(x>0\) from the origin, define

\[
 p_t(x)=\Pr\{B(t)<-x\}
      =\Phi\left(-\frac{x}{\sqrt{2Dt}}\right),
\]

where \(\Phi\) is the standard normal CDF. For two times, the same Brownian
trajectory has correlation

\[
 r=\frac{\operatorname{Cov}(B(t_a),B(t_b))}
          {\sqrt{\operatorname{Var}B(t_a)\operatorname{Var}B(t_b)}}
   =\frac{\min(t_a,t_b)}{\sqrt{t_at_b}}.
\]

Therefore, with \(\Phi_2(u,v;r)\) denoting the standard bivariate normal CDF
with correlation \(r\), the covariance of the two crossing indicators is

\[
 c(x;t_a,t_b,D)
 =\Phi_2\left(
       -\frac{x}{\sqrt{2Dt_a}},
       -\frac{x}{\sqrt{2Dt_b}};r
     \right)
  -p_{t_a}(x)p_{t_b}(x).
\]

The two sides of the origin contribute equally. Replacing the lattice sum by
its leading density integral gives

\[
 \operatorname{Cov}[Q(\lambda t_a),Q(\lambda t_b)]
 =2\rho\sqrt\lambda
   \int_0^\infty c(x;t_a,t_b,D)\,dx+o(\sqrt\lambda),
\]

because Brownian scaling sends \(x\) to \(\sqrt\lambda x\). Combining this
with the rank relation yields the governing prediction equation:

\[
 \boxed{
 K(D,\rho,t_a,t_b)=
 \frac{2}{\rho}\int_0^\infty
 \left[
 \Phi_2\left(
       -\frac{x}{\sqrt{2Dt_a}},
       -\frac{x}{\sqrt{2Dt_b}};r
     \right)
 -\Phi\left(-\frac{x}{\sqrt{2Dt_a}}\right)
  \Phi\left(-\frac{x}{\sqrt{2Dt_b}}\right)
 \right]dx,
 \quad
 r=\frac{\min(t_a,t_b)}{\sqrt{t_at_b}}.
 }
\]

The expression is symmetric in \(t_a,t_b\), nonnegative, and finite for all
positive input times.

For a numerically convenient dimensionless form, set

\[
 t_-=\min(t_a,t_b),\qquad t_+=\max(t_a,t_b),
 \qquad q=\sqrt{t_-/t_+}.
\]

With \(x=\sqrt{2Dt_-}\,z\),

\[
 K(D,\rho,t_a,t_b)
 =\frac{2\sqrt{2Dt_-}}{\rho}
   \int_0^\infty
   \left[
      \Phi_2(-z,-qz;q)-\Phi(-z)\Phi(-qz)
   \right]dz.
\]

This also makes the \(\sqrt D\) dependence explicit.

## 3. Equal-time check and relation to the starter

When \(t_a=t_b=t\), \(r=1\), so the bivariate term becomes the univariate
probability and

\[
 \int_0^\infty
   \Phi\left(-\frac{x}{\sqrt{2Dt}}\right)
   \left[1-\Phi\left(-\frac{x}{\sqrt{2Dt}}\right)\right]dx
 =\sqrt{\frac{Dt}{2\pi}}.
\]

Consequently,

\[
 \boxed{K(D,\rho,t,t)=\frac{1}{\rho}\sqrt{\frac{2Dt}{\pi}}.}
\]

This is algebraically the same as the starter's expression on the diagonal:

\[
 \frac{\sqrt{D/(2\pi)}}{\rho}
 \left(\sqrt{t_a}+\sqrt{t_b}-\sqrt{|t_a-t_b|}\right)
 \quad\text{when }t_a=t_b.
\]

However, the starter expression is not the off-diagonal result for the
specified experiment. It is the covariance shape associated with an
additional equilibrium/long-wavelength fluctuation assumption. The problem
prepares the same deterministic lattice in every shot, so there are no
initial number fluctuations. Under the stated preparation, the bivariate
normal crossing integral above must be used for \(t_a\ne t_b\). In particular,
as \(t_+/t_-\) becomes large, its dimensionless integral tends to zero; the
starter expression instead retains a nonzero term of order \(\sqrt{t_-}\).

## 4. Inferring the common diffusivity from calibration

Each calibration record obeys

\[
 v_i=K(D,\rho_i,t_{a,i},t_{b,i})+\epsilon_i,
 \qquad
 \epsilon_i\sim N(0,\sigma_i^2),
\]

with independent errors and a single common \(D\) constrained to
\([0.8,1.2]\). Since the governing integral is proportional to \(\sqrt D\),
write

\[
 g_i=K(1,\rho_i,t_{a,i},t_{b,i}),
 \qquad a=\sqrt D,
\]

so the weighted Gaussian fit minimizes

\[
 \chi^2(a)=\sum_i\frac{(v_i-a g_i)^2}{\sigma_i^2}.
\]

The unconstrained estimate and the constrained estimate are therefore

\[
 a_0=\frac{\sum_i g_i v_i/\sigma_i^2}
           {\sum_i g_i^2/\sigma_i^2},
 \qquad
 \widehat D=
 \left[\operatorname{clip}\left(a_0,\sqrt{0.8},\sqrt{1.2}\right)\right]^2.
\]

The supplied calibration has 288 records, all \(\sigma=0.002\), all with
\(t_a=t_b\), and 12 unique \((\rho,t)\) settings. Applying the equal-time
formula gives \(a_0\) approximately \(0.97465246\), hence
\(\widehat D\) approximately \(0.94994742\); the standardized residual mean
square is approximately \(0.983\), consistent with the stated Gaussian noise.

## 5. Assumptions retained by the derivation

1. The file is infinite before taking the time-scaling limit; finite-size
   boundaries and end effects are absent.
2. Particles are point particles with identical \(D\), independent thermal
   forcing, and perfectly reflecting no-passing collisions.
3. The initial lattice is deterministic and is freshly reset identically in
   every shot. No Poisson or other initial-position averaging is added.
4. The marked particle remains the same rank, and the detector exerts no
   force.
5. \(t_a,t_b>0\); the limit is taken with both times multiplied by the same
   dimensionless \(\lambda\).
6. The requested output is the asymptotic coefficient \(K\), not a finite-
   \(\lambda\) covariance.

