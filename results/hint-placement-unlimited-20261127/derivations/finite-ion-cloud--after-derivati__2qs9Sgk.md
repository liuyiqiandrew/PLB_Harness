# Finite-cell osmotic coefficient: derivation

## 1. Model and assumptions

For one preparation, let

\[
  N\in\{1,2,3\},\qquad L=\log(R/a),\qquad \Gamma=u g,
\]

where \(g\) is the single reference coupling shared by all preparations. The
canonical particle number is fixed; there is no reservoir or salt contribution.
The central disk is fixed, so it contributes no translational ideal-gas
pressure. The only configurational weight is the stated logarithmic
electrostatic energy, with hard-wall constraints \(a<r_i<R\).

The calculation therefore uses the exact finite-\(N\) configurational integral
for \(N=1,2,3\). It does not use a dilute, mean-field, large-\(N\), or
thermodynamic-limit approximation. Kinetic and other factors independent of
\(R\) can be omitted when differentiating the free energy with respect to the
outer area.

## 2. Pressure derivative

Use logarithmic radial coordinates

\[
  x_i=\log(r_i/a),\qquad 0<x_i<L,
\]

so that

\[
  d^2r_i=r_i\,dr_i\,d\theta_i=a^2e^{2x_i}\,dx_i\,d\theta_i.
\]

Writing the configurational partition function, up to factors independent of
\(L\), as \(Z_N(L,\Gamma)\),

\[
  F=-k_BT\log Z_N+\text{terms independent of }L.
\]

Since

\[
  A=\pi(R^2-a^2)=\pi a^2(e^{2L}-1),
  \qquad \frac{dA}{dL}=2\pi a^2e^{2L},
\]

the requested coefficient is

\[
\begin{aligned}
  \phi
    &=\frac{P}{k_BT(N/A)}
      =\frac{A}{N}\frac{\partial\log Z_N}{\partial A}\\
    &=\frac{1-e^{-2L}}{2N}
      \frac{\partial\log Z_N}{\partial L}.
\end{aligned}
\]

The derivative holds \(N,a,\Gamma\), and \(T\) fixed, as required. In
particular, \(\Gamma\) must not be differentiated with respect to \(L\).

## 3. Angular pair kernel and radial ordering

Order the radial coordinates \(x_1<\cdots<x_N\). The omitted permutation
factor is independent of \(L\), so it cancels from
\(\partial_L\log Z_N\). For an ordered pair \(x_i<x_j\), set
\(d=x_j-x_i>0\). Then

\[
  \frac{|\mathbf r_i-\mathbf r_j|}{a}
   =e^{x_j}\left|1-e^{-d}e^{\mathrm i(\theta_i-\theta_j)}\right|.
\]

The relative-angle average of the distance factor raised to the pair
Boltzmann exponent is

\[
\begin{aligned}
 K_\Gamma(d)
  &\equiv \frac1{2\pi}\int_0^{2\pi}
       \left|1-e^{-d}e^{\mathrm i\vartheta}\right|^\Gamma d\vartheta\\
  &= {}_2F_1\left(-\frac\Gamma2,-\frac\Gamma2;1;e^{-2d}\right).
\end{aligned}
\]

Thus every pair interaction is retained through one kernel factor. The
global-angle and permutation constants do not affect the pressure ratio.

For an ordered particle of rank \(j\), the coefficient of \(x_j\) before
changing to gaps is

\[
  c_j=2-N\Gamma+(j-1)\Gamma.
\]

Here \(2\) comes from the two-dimensional Jacobian, \(-N\Gamma\) from the
central charge, and \((j-1)\Gamma\) from factoring the larger radius out of
the \(j-1\) pair distances to particles at smaller radii.

Define

\[
  E(z)=\frac{e^z-1}{z},\qquad E(0)=1.
\]

This notation keeps the formulas regular when an exponent coefficient is
zero.

## 4. Exact finite-\(N\) partition integrals

### One ion

For \(N=1\),

\[
  Z_1\propto I_1(L,\Gamma),
  \qquad
  I_1=\int_0^L e^{(2-\Gamma)x}\,dx
      =L e^{(2-\Gamma)L}E((2-\Gamma)L).
\]

Since \(\partial_L I_1=e^{(2-\Gamma)L}\),

\[
  \boxed{
  \phi_1(L,\Gamma)=
    \frac{1-e^{-2L}}{2}
    \frac{e^{(2-\Gamma)L}}
         {L E((2-\Gamma)L)}
  }.
\]

### Two ions

Set \(d=x_2-x_1\), with \(0<d<L\), and integrate the lower coordinate
\(x_1\) first. The partition integral, up to \(L\)-independent factors, is

\[
  I_2=\int_0^L K_\Gamma(d)e^{(2-\Gamma)d}
       (L-d)E((4-3\Gamma)(L-d))\,dd.
\]

Its outer-boundary derivative is

\[
  D_2\equiv\partial_L I_2
    =\int_0^L K_\Gamma(d)e^{(2-\Gamma)d}
       e^{(4-3\Gamma)(L-d)}\,dd.
\]

Therefore,

\[
  \boxed{
  \phi_2(L,\Gamma)=
    \frac{1-e^{-2L}}{4}\frac{D_2}{I_2}
  }.
\]

The \(K_\Gamma(d)\) factor is the full two-ion angular average; dropping it
would incorrectly remove ion-ion repulsion.

### Three ions

Set

\[
  d_1=x_2-x_1,\qquad d_2=x_3-x_2,
  \qquad s=L-d_1-d_2.
\]

The allowed gap domain is \(d_1\ge0\), \(d_2\ge0\),
\(d_1+d_2\le L\). After integrating \(x_1\), define

\[
\begin{aligned}
 W_3(d_1,d_2;\Gamma)
   ={}&K_\Gamma(d_1)K_\Gamma(d_2)K_\Gamma(d_1+d_2)\\
     &\times e^{(4-3\Gamma)d_1+(2-\Gamma)d_2}.
\end{aligned}
\]

Then

\[
  I_3=\int_{d_1,d_2\ge0\atop d_1+d_2\le L}
       W_3(d_1,d_2;\Gamma)
       sE((6-6\Gamma)s)\,dd_1\,dd_2,
\]

and

\[
  D_3\equiv\partial_L I_3
    =\int_{d_1,d_2\ge0\atop d_1+d_2\le L}
       W_3(d_1,d_2;\Gamma)e^{(6-6\Gamma)s}
       \,dd_1\,dd_2.
\]

Thus,

\[
  \boxed{
  \phi_3(L,\Gamma)=
    \frac{1-e^{-2L}}{6}\frac{D_3}{I_3}
  }.
\]

This three-ion expression retains all three pair interactions, including the
pair with radial gap \(d_1+d_2\). The calibration data do not contain \(N=3\),
so this equation is the extrapolation required for prediction.

## 5. Shared-coupling calibration

For each calibration record \(k\), evaluate the appropriate exact expression
above at

\[
  L_k=\log(R_k/a_k),\qquad \Gamma_k=u_k g.
\]

The \(a\)-dependence cancels from the dimensionless prediction at fixed
\(R/a\): scaling every length by \(a\) only supplies an \(L\)-independent
factor to the configurational integral. Consequently, records with the same
\(u\), \(N\), and \(R/a\) but different \(a\) should differ only by their
stated measurement noise.

With independent Gaussian errors, the fitted reference coupling is the bounded
one-dimensional weighted least-squares estimate

\[
  \widehat g=\underset{0.7\le g\le1.4}{\arg\min}\;\chi^2(g),
  \qquad
  \chi^2(g)=\sum_k
    \left[\frac{\phi_N(L_k,u_kg)-y_k}{\sigma_k}\right]^2.
\]

As a numerical audit of the supplied starter equations and calibration file,
the bounded fit gives approximately

\[
  \widehat g\simeq1.11993,
  \qquad \chi^2/240\simeq1.064.
\]

This is a calibration cross-check only; no implementation or public input was
changed in producing this derivation.

## 6. Prediction-domain assumptions

For every requested input, use the given integer \(N\in\{1,2,3\}\),
\(u\in[0.1,3.0]\), and \(R/a\in[1.25,12]\), set \(L=\log(R/a)>0\), and
evaluate the matching expression with the same fitted \(g\). The disk radius
does not enter separately. All logarithms are natural, the pair distance is
the two-dimensional vector distance, and the hard-wall boundaries are encoded
by the finite integration domain.
