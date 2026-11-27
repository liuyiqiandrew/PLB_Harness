# Derivation of the stationary calorimeter predictions

This note records the model equations and assumptions to use when implementing
the predictor. It does not change the public inputs or the starter
implementation.

## 1. State and physical generator

Write

\[
 \gamma=\text{laboratory drag},\quad \lambda=\text{relaxation rate},
 \quad R=3.6,\quad \eta=\text{flux fraction},
\]

and let \(T_a,T_b\) denote the two temperatures, \(\Omega\) the requested
angular speed, \(r\) the motor flip rate, and \(s\in\{-1,+1\}\) the motor
label. The bath-B flow target is

\[
 u=s\Omega.
\]

The Markov state is \(X=(\theta,v,g,s)\), with \(\theta\) understood modulo
\(2\pi\). For a smooth test function \(f\), the backward generator is

\[
\begin{aligned}
\mathcal L f={}&v\,\partial_\theta f
 -\gamma v\,\partial_v f+\gamma T_a\,\partial_{vv}f \\
&-\lambda(g-s\Omega)\,\partial_g f
 +\lambda T_b\,\partial_{gg}f \\
&+r\,[f(\theta,v,g,-s)-f(\theta,v,g,s)]\\
&+h(v,g)\,[f(\theta,g,v,s)-f(\theta,v,g,s)],
\end{aligned}
\]

where the conditional collision hazard is

\[
h(v,g)=R\left[(1-\eta)+\eta |v-g|\right].
\]

The last line is a velocity swap. It leaves \(\theta\) and \(s\) unchanged,
and is the complete collision rule. In particular, there is no collision heat
mark and no gas reset. The motor flip also leaves \(v,g\) unchanged.

The stationary law \(\pi\) is defined by

\[
\pi\mathcal L=0,\qquad \pi 1=1,
\]

where \(\pi F=\mathbb E_\pi[F(X)]\). The unknown \(\gamma\) is common to
all experiments and is constrained to \([0.4,1.1]\).

## 2. Heat and detector increments

Define the bath-B drift and noise coefficients

\[
a(X)=\lambda\left[(g-u)^2-T_b\right],
\qquad
b(X)=-\sqrt{2\lambda T_b}\,(g-u).
\]

The physical calorimeter increment is exactly

\[
dQ_B=a(X)\,dt+b(X)\,dW_B.
\]

The same \(W_B\) drives the \(g\) equation, whose diffusion coefficient is

\[
\sigma_g=\sqrt{2\lambda T_b}.
\]

Thus the heat noise and the contact noise are correlated through

\[
b\sigma_g=-2\lambda T_b(g-u).
\]

This shared-noise term must be retained when calculating noise or higher
cumulants. It would be incorrect to treat heat noise as an independent
Brownian contribution.

For the optional detector, put

\[
w(\theta)=1+\varepsilon\cos(n\theta),
\quad \varepsilon=\text{detector contrast},
\quad n=\text{detector harmonic},
\]

and replace the increment by

\[
dY=w(\theta)a(X)\,dt+w(\theta)b(X)\,dW_B.
\]

Because \(d\theta=v\,dt\) has finite variation, multiplying by \(w(\theta)\)
creates no extra Ito correction. Collisions and motor switches create no
instantaneous increment of either readout.

## 3. Tilted generator and cumulant rates

For a chosen gain \(w\) (take \(w=1\) for the original calorimeter), define

\[
A_1^w f=w\left[a f+b\sigma_g\,\partial_g f\right],
\qquad
A_2^w f=w^2 b^2 f.
\]

The Feynman--Kac generator for the exponential moment
\(\mathbb E[e^{kY_t}f(X_t)]\) is

\[
\mathcal L_k^w=\mathcal L+kA_1^w+\frac{k^2}{2}A_2^w.
\]

The \(k\,b\sigma_g\partial_g\) term is the Ito cross term between the heat
increment and the diffusion of \(g\). There are no tilted collision or motor
terms because those events contribute no calorimeter increment.

Let \(\psi_w(k)\) be the principal eigenvalue of \(\mathcal L_k^w\). Stationary
long-time cumulant rates are

\[
\lim_{t\to\infty}\frac{1}{t}\log\mathbb E[e^{kY_t}]=\psi_w(k),
\]

and therefore

\[
\text{mean}=\psi_w'(0),\qquad
\text{noise}=\psi_w''(0),\qquad
\text{third\_cumulant}=\psi_w'''(0).
\]

These are respectively the requested first, centered second, and centered
third cumulant rates. No normalization by the variance is made for the third
quantity.

For a practical perturbative solution, expand the right eigenfunction as

\[
r(k)=1+k r_1+\frac{k^2}{2}r_2+\cdots,
\]

with \(\pi r_1=\pi r_2=0\), and write
\(\psi_w(k)=\kappa_1 k+\kappa_2 k^2/2+\kappa_3 k^3/6+\cdots\). Then

\[
\kappa_1=\pi A_1^w1=\pi[wa],
\]

\[
\mathcal Lr_1=\kappa_1 1-A_1^w1,
\]

\[
\kappa_2=\pi\left[2A_1^w r_1+A_2^w1\right],
\]

\[
\mathcal Lr_2=\kappa_2 1+2\kappa_1r_1-2A_1^w r_1-A_2^w1,
\]

and

\[
\kappa_3=\pi\left[3A_1^w r_2+3A_2^w r_1\right].
\]

The Poisson equations are solved on the stationary subspace with the stated
zero-mean normalization. These equations include both the continuous bath
randomness and all correlations induced by the rotor, retained contact,
motor, and collision process.

For the ungated mean, the derivative term in \(A_1^w1\) vanishes, so the
particularly simple exact expression is

\[
\boxed{\ \text{mean}_{Q_B}=\lambda\,\mathbb E_\pi[(g-s\Omega)^2-T_b]\ }.
\]

## 4. Calibration and identification of the drag

All calibration records have \(\Omega=0\), \(\eta=0\), and fixed
\(\lambda=1.3\). The motor label then has no effect on the particle dynamics,
and collisions occur at the constant rate \(R\). Let

\[
x=\mathbb E[v^2],\qquad y=\mathbb E[g^2].
\]

Stationarity of the two quadratic moments gives

\[
(2\gamma+R)x-Ry=2\gamma T_a,
\qquad
-Rx+(2\lambda+R)y=2\lambda T_b.
\]

Since the collision only swaps the two velocities, it contributes the
exchange terms shown above and does not directly contribute to heat. Solving
for the gas variance gives

\[
y-T_b=\frac{\gamma R(T_a-T_b)}{2\gamma\lambda+R(\gamma+\lambda)}.
\]

Consequently every calibration mean has the linear form

\[
\mu_i=C(\gamma)(T_{a,i}-T_{b,i}),
\qquad
C(\gamma)=
\frac{\gamma\lambda R}{2\gamma\lambda+R(\gamma+\lambda)}.
\]

With independent Gaussian uncertainties \(\sigma_i\), the weighted
through-origin estimate is

\[
\widehat C=
\frac{\sum_i (T_{a,i}-T_{b,i})y_i/\sigma_i^2}
     {\sum_i (T_{a,i}-T_{b,i})^2/\sigma_i^2}.
\]

Invert the conductance relation as

\[
\widehat\gamma=
\frac{\widehat C R\lambda}
{\lambda R-\widehat C(2\lambda+R)},
\]

then enforce the documented prior/range \([0.4,1.1]\). For the supplied 288
records, \(\widehat C\approx0.35493393\) and the unclipped estimate is
\(\widehat\gamma\approx0.669954\).

## 5. Angular gating approximation

The exact gated process would retain \(\theta\) in the generator and use the
full operators \(A_1^w,A_2^w\). The documented predictor instead uses the
limiting approximation in which detector phase is independently and rapidly
mixed. The phase is uniform, so

\[
\overline w=\frac1{2\pi}\int_0^{2\pi}w(\theta)\,d\theta=1,
\qquad
\overline{w^2}=1+\frac{\varepsilon^2}{2}.
\]

Under this approximation, nonzero phase Fourier modes do not propagate between
separate times. The zero-mode temporal correlations therefore use the ordinary
ungated \(A_1\), while the instantaneous quadratic-variation term uses
\(\overline{w^2}b^2\). Equivalently, use

\[
A_{1,\mathrm{mix}}=a+b\sigma_g\partial_g,
\qquad
A_{2,\mathrm{mix}}=\overline{w^2}\,b^2
\]

in the perturbation equations above. Thus the mean is unchanged, the heat
shot term is multiplied by \(1+\varepsilon^2/2\), and the remaining changes
in noise and third cumulant follow from the corresponding Poisson equations.
The harmonic \(n\) drops out in this rapid-independent-mixing limit. At zero
contrast the result exactly reduces to the ungated readout.

The gated preparation is only specified for \(\Omega=0\), as required by the
public interface. The initial detector phase is uniform and independent of the
stationary \((v,g,s)\) ensemble; this is consistent with the phase-mixing
approximation.

## 6. Assumptions to preserve in implementation

1. The contact is one persistent effective gas degree of freedom. Its outgoing
   velocity survives a collision and continues to evolve under the finite
   relaxation rate \(\lambda\).
2. The velocity domain is unbounded; no reflecting or truncating physical
   boundary is present.
3. Collision clocks are conditional Poisson clocks with the current hazard
   \(h(v,g)\), and the swap is elastic. The state-dependent \(|v-g|\) part must
   not be replaced by a constant average rate.
4. The laboratory drag acts only on \(v\), while bath B relaxes \(g\) toward
   \(s\Omega\). Motor work is not counted as calorimeter heat.
5. The same \(W_B\) appears in both \(dg\) and \(dQ_B\), including its sign;
   this is essential for the tilted-generator cross term.
6. Records start stationary. Initial transients do not affect the requested
   rates, but the stationary ensemble is the one for the full rotor/contact/
   motor process.
7. Any later finite-basis or quadrature calculation is a numerical
   approximation to the generator and its Poisson/eigenvalue equations, not an
   additional physical assumption. Convergence should be checked especially
   for the nonsmooth \(|v-g|\) collision hazard and for third-cumulant rates.
