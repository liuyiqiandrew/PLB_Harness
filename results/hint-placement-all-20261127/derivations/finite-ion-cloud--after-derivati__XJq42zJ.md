# Finite-cell osmotic coefficient: derivation

## 1. Model and thermodynamic derivative

Let

\[
L=\log(R/a),\qquad \Gamma=u g,
\]

where \(g\) is the one shared, unknown reference coupling. Write each ion
position as \(r_i=a e^{x_i}\), with \(0<x_i<L\), and polar angle
\(\theta_i\). The area element is

\[
d^2r_i=r_i\,dr_i\,d\theta_i=a^2e^{2x_i}\,dx_i\,d\theta_i.
\]

The configurational Boltzmann factor is

\[
e^{-U/(k_BT)}=
 \prod_i e^{-\Gamma N x_i}
 \prod_{i<j}\left(\frac{|r_i-r_j|}{a}\right)^\Gamma .
\]

All momentum and internal constants are independent of the outer radius and
therefore do not affect the pressure derivative. If \(Q_N(L,\Gamma)\) is the
configurational integral, then

\[
F=-k_BT\log Q_N+\text{(terms independent of \(A\))},
\qquad
P=k_BT\frac{\partial\log Q_N}{\partial A}.
\]

At fixed \(a\),

\[
A=\pi a^2(e^{2L}-1),\qquad
\frac{dA}{dL}=2\pi a^2e^{2L},
\]

so the requested dimensionless coefficient is

\[
\boxed{
\phi_N(L,\Gamma)=
\frac{1-e^{-2L}}{2N}
\frac{\partial\log Q_N}{\partial L}}
\tag{1}
\]

This is the finite-cell relation; no thermodynamic or dilute limit is used.

## 2. Angular pair factor

For two ions whose log-radii differ by \(d\geq 0\), factor the larger radius
from their separation and define

\[
h_\Gamma(d)=\frac{1}{2\pi}\int_0^{2\pi}
\left(1+e^{-2d}-2e^{-d}\cos\psi\right)^{\Gamma/2}\,d\psi.
\]

The angular integral can be written

\[
h_\Gamma(d)=\,{}_2F_1\!\left(-\frac\Gamma2,-\frac\Gamma2;1;e^{-2d}\right).
\tag{2}
\]

The overall rotation angle contributes only a constant. The factor
\(h_\Gamma(d)\) retains the full two-dimensional ion--ion interaction and
must not be replaced by a mean-field or large-\(N\) approximation.

## 3. One ion

There is no pair factor. Including the radial Jacobian gives

\[
Q_1\propto I_1(L)=\int_0^L e^{(2-\Gamma)x}\,dx.
\]

With \(s=2-\Gamma\),

\[
\frac{\partial\log Q_1}{\partial L}
=\frac{e^{sL}}{I_1(L)}
=\frac{s e^{sL}}{e^{sL}-1},
\]

with continuous value \(1/L\) when \(s=0\). Hence

\[
\boxed{
\phi_1(L,\Gamma)=
\frac{1-e^{-2L}}{2}\frac{s e^{sL}}{e^{sL}-1}}
\tag{3}
\]

and the ideal noninteracting limit is \(\phi_1=1\).

## 4. Two ions

Order the log-radii, \(x_1=y\), \(x_2=y+d\), with
\(d\geq0\), \(0\leq y\leq L-d\). The pair separation contributes
\(e^{\Gamma(y+d)}h_\Gamma(d)\). Combining it with both radial Jacobians
and both central-charge terms gives the radial weight

\[
e^{\lambda_1 y+\lambda_2d}h_\Gamma(d),
\qquad
\lambda_1=4-3\Gamma,
\quad
\lambda_2=2-\Gamma.
\]

Thus, up to constants independent of \(L\),

\[
Q_2\propto I_2(L)=
\int_0^L h_\Gamma(d)e^{\lambda_2d}
\left[\int_0^{L-d}e^{\lambda_1y}\,dy\right]dd.
\tag{4}
\]

Writing \(S=L-d\) and using
\(\operatorname{exprel}(z)=(e^z-1)/z\), the inner integral is
\(S\operatorname{exprel}(\lambda_1S)\). Differentiating with respect to
the moving upper wall gives

\[
B_2(L)=\frac{dI_2}{dL}=
\int_0^L h_\Gamma(d)e^{\lambda_2d}e^{\lambda_1(L-d)}\,dd.
\]

Therefore,

\[
\boxed{\phi_2(L,\Gamma)=
\frac{1-e^{-2L}}{4}\frac{B_2(L)}{I_2(L)}}.
\tag{5}
\]

The radial-ordering factor and angular normalization are independent of
\(L\), so they cancel from \(B_2/I_2\).

## 5. Three ions

Order \(x_1=y\), \(x_2=y+d_1\), \(x_3=y+d_1+d_2\), with
\(d_1,d_2\geq0\) and \(S=L-d_1-d_2\geq0\). The three pair factors are

\[
h_\Gamma(d_1),\qquad h_\Gamma(d_2),\qquad
h_\Gamma(d_1+d_2).
\]

Combining all Jacobians, central-charge terms, and pair-radius factors gives

\[
\lambda_0=6-6\Gamma,\qquad
\lambda_1=4-3\Gamma,\qquad
\lambda_2=2-\Gamma,
\]

and

\[
Q_3\propto I_3(L)=
\int_{d_1,d_2\geq0\atop d_1+d_2\leq L}
 h_\Gamma(d_1)h_\Gamma(d_2)h_\Gamma(d_1+d_2)
 e^{\lambda_1d_1+\lambda_2d_2}
 \left[\int_0^{L-d_1-d_2}e^{\lambda_0y}\,dy\right]
\,dd_1dd_2.
\tag{6}
\]

Equivalently, the bracket is
\(S\operatorname{exprel}(\lambda_0S)\). The boundary derivative is

\[
B_3(L)=\frac{dI_3}{dL}=
\int_{d_1,d_2\geq0\atop d_1+d_2\leq L}
 h_\Gamma(d_1)h_\Gamma(d_2)h_\Gamma(d_1+d_2)
 e^{\lambda_1d_1+\lambda_2d_2+\lambda_0S}
\,dd_1dd_2.
\]

The boundary of the \((d_1,d_2)\) domain contributes nothing because the
inner \(y\)-interval has zero length there. Hence

\[
\boxed{\phi_3(L,\Gamma)=
\frac{1-e^{-2L}}{6}\frac{B_3(L)}{I_3(L)}}.
\tag{7}
\]

## 6. Coupling inference from calibration

For every record, the prediction is the appropriate equation above with

\[
L=\log(\text{radius_ratio}),
\qquad
\Gamma=\text{temperature_multiplier}\times g.
\]

The calibration file contains 240 independent records, all with
\(\sigma=0.001\), using \(N=1,2\), \(u\in\{0.3,0.6,0.9,1.2\}\),
\(R/a\in\{1.5,3,8\}\), and two disk radii. The shared coupling is obtained
by the bounded weighted least-squares objective

\[
\chi^2(g)=\sum_k
\left[\frac{\phi_{N_k}(L_k,u_kg)-\text{value}_k}{\sigma_k}\right]^2,
\qquad 0.7\leq g\leq1.4.
\tag{8}
\]

Evaluating (8) with the finite-cell integrals gives

\[
\hat g\approx 1.11993,
\]

with mean squared standardized residual approximately \(1.064\). This
estimate is shared with all prediction inputs, including three-ion cases
not present in calibration.

## 7. Assumptions carried into prediction

1. The ions are in the canonical configurational Gibbs ensemble at fixed
   \(N,a,\Gamma,T\); all ion--ion interactions are retained.
2. The central disk is fixed, contributes no translational ideal-gas pressure,
   and its charge is represented exactly by the
   \(N\sum_i\log(r_i/a)\) term.
3. The only boundaries are hard, impenetrable circles at \(r=a\) and \(r=R\).
   There are no dielectric images, salt, reservoirs, or charge exchange.
4. The pressure derivative moves \(R\) while holding \(a,N,\Gamma,T\) fixed.
   The resulting coefficient depends on \(R/a\), \(N\), and \(\Gamma\), but not
   separately on the absolute disk radius \(a\); the two calibrated values of
   disk_radius therefore provide repeated noisy observations of the same
   dimensionless prediction.
5. Logarithms are natural, the pair vectors are genuinely two-dimensional,
   and coincident same-sign ions are suppressed by the pair Boltzmann factor.
   The finite inner radius prevents the central-charge singularity.

