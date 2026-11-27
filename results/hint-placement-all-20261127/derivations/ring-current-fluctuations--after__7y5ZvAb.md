# Derivation of the ring-current prediction

## 1. Microscopic process and observable

Let η = (η_0, …, η_{L-1}) with η_i ∈ {0,1}, indices understood
modulo L, and restrict the state space to

\[
  \sum_i \eta_i=L/2.
\]

For a configuration η, a successful right jump across bond i has rate

\[
  c_i^+(\eta)=D e^{E/L}\eta_i(1-\eta_{i+1}),
\]

and a successful left jump has rate

\[
  c_i^-(\eta)=D e^{-E/L}\eta_i(1-\eta_{i-1}).
\]

Blocked attempts do not appear in either rate. Define
\[
  K_t=J_+(t)-J_-(t),
  \qquad Q_t=K_t/L.
\]

The factor D multiplies every transition rate and hence fixes the physical
clock. It is not absorbed into a rescaling of t.

## 2. Long-time SCGF as a tilted-generator eigenvalue

For fixed finite L, introduce the counting tilt for Q_t. A right transition
is multiplied by \(e^{\lambda/L}\), and a left transition by
\(e^{-\lambda/L}\). Thus, writing \(\eta^{i\to j}\) for the configuration
after a successful hop, the tilted generator acting on a test function f is

\[
\begin{aligned}
 (\mathcal L_{L,\lambda}f)(\eta)
 ={}&\sum_i c_i^+(\eta)e^{\lambda/L}
       f(\eta^{i\to i+1})
     +\sum_i c_i^-(\eta)e^{-\lambda/L}
       f(\eta^{i\to i-1})\\
 &-\left[\sum_i c_i^+(\eta)+\sum_i c_i^-(\eta)\right]f(\eta).
\end{aligned}
\]

The escape-rate diagonal is left physical (untilted); only jumps receive the
Feynman--Kac weights. If \(\alpha_L(E,\lambda;D)\) denotes the dominant
eigenvalue of this finite-state tilted generator, then

\[
 \lim_{t\to\infty}\frac1t
 \log\mathbb E[e^{\lambda Q_t}]=\alpha_L(E,\lambda;D),
\]

and the requested order of limits is

\[
 \psi(E,\lambda;D)=\lim_{\substack{L\to\infty\\L\ { even}}}
 L\,\alpha_L(E,\lambda;D).
\]

The fixed-particle process is irreducible for D>0, so the long-time dominant
eigenvalue does not depend on which initial distribution in the sector is
used. The stated uniform initial distribution is therefore consistent with,
but does not alter, the asymptotic eigenvalue.

## 3. Weak-field, homogeneous half-filled branch

At fixed E and fixed λ, the microscopic field and counting tilt are both
O(1/L). The half-filled ring has homogeneous density

\[
  \rho=1/2,
  \qquad \rho(1-\rho)=1/4.
\]

The leading translationally invariant hydrodynamic saddle is the relevant
branch for the requested prediction domain. Its right and left successful
event intensities per bond are, to leading order,

\[
  D\rho(1-\rho)e^{E/L},
  \qquad
  D\rho(1-\rho)e^{-E/L}.
\]

Consequently, the homogeneous contribution to the finite-L tilted growth
rate is

\[
\begin{aligned}
 \alpha_L^{\rm hom}
  & =LD\rho(1-\rho)
    \left[
      e^{E/L}(e^{\lambda/L}-1)
      +e^{-E/L}(e^{-\lambda/L}-1)
    \right]\\
  & =2LD\rho(1-\rho)
    \left[\cosh\!\left(\frac{E+\lambda}{L}\right)
          -\cosh\!\left(\frac E L\right)\right].
\end{aligned}
\]

Expanding at fixed E and λ gives

\[
 \alpha_L^{\rm hom}
 =\frac{D\rho(1-\rho)}{L}
   \left[(E+\lambda)^2-E^2\right]+O(L^{-3}).
\]

After multiplication by L and setting \(\rho=1/2\), the governing prediction
is therefore

\[
 \boxed{\displaystyle
   \psi(E,\lambda;D)=
   \frac D4\,\lambda(\lambda+2E). }
\]

This is in inverse microscopic time units. It has the required checks

\[
 \psi(E,0;D)=0,
 \qquad
 \partial_\lambda\psi(E,0;D)=DE/2,
 \qquad
 \partial_\lambda^2\psi(E,0;D)=D/2.
\]

The first derivative agrees with the mean total net jump rate: there are L
bonds, the right-minus-left rate per bond is
\(2D\sinh(E/L)\rho(1-\rho)\), and the result tends to DE/2. The second
derivative is the leading current-noise strength after the prescribed L
scaling.

The formula also obeys the current fluctuation symmetry

\[
  \psi(E,\lambda;D)=\psi(E,-2E-\lambda;D),
\]

which explains the reflected bias interval in the public domain. The
prediction uses the homogeneous leading branch; finite-L corrections,
microscopic transient effects, blocked-attempt counts, and any alternate
large-deviation saddle are outside the requested leading asymptotic model.

## 4. Calibration equation and parameter fit

For calibration record n, let

\[
  E_n=\texttt{input.field},\qquad
  \lambda_n=\texttt{input.bias},\qquad
  g_n=\frac{\lambda_n(\lambda_n+2E_n)}4.
\]

The documented noise model is

\[
  y_n=Dg_n+\varepsilon_n,
  \qquad
  \varepsilon_n\stackrel{\rm independent}{\sim}
  \mathcal N(0,\sigma_n^2).
\]

Thus the Gaussian maximum-likelihood estimate, with the required physical
bound on diffusivity, is the weighted least-squares estimate clipped to the
interval [0.8, 1.2]:

\[
 \widehat D=
 \operatorname{clip}_{[0.8,1.2]}
 \left(
 \frac{\sum_n g_n y_n/\sigma_n^2}
      {\sum_n g_n^2/\sigma_n^2}\right).
\]

Repeated inputs remain independent terms in these sums. Applying this
equation to the supplied calibration records gives an unconstrained estimate
of approximately \(D=0.9370\), already inside the required interval. A
prediction is then the raw value \(Dg\), with no clipping of \(\psi\) itself.

## 5. Scope assumptions for the next implementation

* Inputs are finite real values in the documented public domain; E and λ are
  dimensionless and D carries inverse-microscopic-time units.
* The implementation should preserve the one-parameter API and store only the
  fitted diffusivity as the model parameter.
* An empty prediction list maps to an empty one-dimensional numerical array.
* Public inputs and calibration records are data, not files to rewrite; this
  derivation does not require changing them.
