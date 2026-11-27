# Derivation of the finite-cell osmotic coefficient

## Scope and assumptions

The model is the canonical configurational ensemble described in the README:

- \(N\in\{1,2,3\}\) indistinguishable mobile point ions are confined to
  \(a<r<R\). The central disk and the outer circle are hard, fixed walls.
- The dimensionless coupling at one experiment is
  \[
  \Gamma=u g,
  \]
  where \(u\) is supplied and the unknown reference coupling \(g\) is shared by
  all preparations and constrained to \(0.7\leq g\leq 1.4\).
- The canonical energy includes every ion-ion pair. There is no reservoir,
  salt, dielectric image, or large-\(N\)/dilute approximation.
- Pressure is obtained by varying \(R\) at fixed \(N,a,\Gamma,T\). The fixed
  disk has no center-of-mass translational partition factor.

The calibration file contains 240 independent records, all with
\(\sigma=0.001\), using only \(N=1,2\). The supplied values of \(u\) are
0.3, 0.6, 0.9, and 1.2; the radius ratios are 1.5, 3, and 8; and the two
disk radii are 0.7 and 1.6 nm. The disk-radius variation is a useful check of
the scale-free reduction below: at fixed \(R/a\), the predicted dimensionless
coefficient is independent of the absolute \(a\).

## Partition function and pressure

Set
\[
  L=\ln(R/a),\qquad x_i=\ln(r_i/a),
\]
so \(0<x_i<L\), \(r_i=a e^{x_i}\), and
\[
  d^2r_i=a^2e^{2x_i}\,dx_i,d\theta_i.
\]
The configurational Boltzmann factor is
\[
  e^{-U/(k_BT)}
  =\exp\left(-\Gamma N\sum_i x_i\right)
    \prod_{i<j}\left(\frac{|\mathbf r_i-\mathbf r_j|}{a}\right)^\Gamma.
\]
Thus, apart from factors independent of \(R\) (thermal wavelengths, \(1/N!\),
and powers of \(a\)), the configurational partition function is an integral
over \(x_i\in(0,L)\) and the angles. Those omitted factors do not contribute
to the pressure derivative.

Let \(Q_N(L,\Gamma)\) denote this \(R\)-dependent integral. Since
\[
  A=\pi(R^2-a^2)=\pi a^2(e^{2L}-1),
  \qquad \frac{dA}{dL}=2\pi R^2,
\]
and \(F=-k_BT\ln Z\),
\[
  \frac{P}{k_BT}=\frac{\partial\ln Q_N}{\partial A}
  =\frac{1}{2\pi R^2}\frac{\partial\ln Q_N}{\partial L}.
\]
Using \(\bar n=N/A\), the desired coefficient is therefore
\[
  \boxed{
  \phi_N(L,\Gamma)=
  \frac{1-e^{-2L}}{2N}
  \frac{\partial}{\partial L}\ln Q_N(L,\Gamma)
  }.
\]

This relation includes the ions' canonical configurational entropy. It does
not add a separate pressure term for the fixed central disk.

For compact expressions below, define
\[
  E(c,s)=\int_0^s e^{cy}\,dy
  =\begin{cases}(e^{cs}-1)/c,&c\ne0,\\s,&c=0.\end{cases}
\]
Numerically, \(E(c,s)=s\,\operatorname{exprel}(cs)\) is preferable near
\(c=0\).

## One ion

For one ion the radial integrand is \(e^{(2-\Gamma)x}\), so, up to an
\(L\)-independent constant,
\[
  Q_1(L,\Gamma)=E(2-\Gamma,L),
  \qquad
  \frac{\partial Q_1}{\partial L}=e^{(2-\Gamma)L}.
\]
Consequently,
\[
  \boxed{
  \phi_1(L,\Gamma)=
  \frac{1-e^{-2L}}{2}
  \frac{e^{(2-\Gamma)L}}{E(2-\Gamma,L)}
  }.
\]

## Two ions

Order the radial coordinates and write
\[
  x_1=y,\qquad x_2=y+d,\qquad 0<d<L,
  \qquad 0<y<L-d.
\]
For an angular gap \(\vartheta\), define
\[
  H_\Gamma(d,\vartheta)
  =\left(1+e^{-2d}-2e^{-d}\cos\vartheta\right)^{\Gamma/2}.
\]
The normalized angular pair factor is
\[
  K_\Gamma(d)
  =\frac{1}{2\pi}\int_0^{2\pi}H_\Gamma(d,\vartheta)\,d\vartheta
  ={}_2F_1\left(-\frac\Gamma2,-\frac\Gamma2;1;e^{-2d}\right).
\]
The radial powers are \(e^{(4-3\Gamma)y+(2-\Gamma)d}\). Hence define
\[
  I_2(L,\Gamma)=
  \int_0^L K_\Gamma(d)e^{(2-\Gamma)d}
       E(4-3\Gamma,L-d)\,dd,
\]
\[
  B_2(L,\Gamma)=
  \int_0^L K_\Gamma(d)e^{(2-\Gamma)d+(4-3\Gamma)(L-d)}\,dd.
\]
Differentiation with respect to \(L\) gives \(I_2'=B_2\); the moving endpoint
at \(d=L\) contributes zero because \(E(c,0)=0\). Therefore,
\[
  \boxed{
  \phi_2(L,\Gamma)=
  \frac{1-e^{-2L}}{4}\frac{B_2(L,\Gamma)}{I_2(L,\Gamma)}
  }.
\]

## Three ions

For the exact three-ion canonical integral, order the radii as
\[
  x_1=y,\qquad x_2=y+d_1,\qquad x_3=y+d_1+d_2,
  \qquad d_1,d_2\ge0,\quad d_1+d_2\le L.
\]
Let \(\alpha=\theta_2-\theta_1\) and
\(\beta=\theta_3-\theta_2\). The three pair factors are then
\[
  H_\Gamma(d_1,\alpha),\qquad
  H_\Gamma(d_2,\beta),\qquad
  H_\Gamma(d_1+d_2,\alpha+\beta).
\]
Their normalized joint angular factor is
\[
  J_\Gamma(d_1,d_2)
  =\frac{1}{(2\pi)^2}\int_0^{2\pi}\!\int_0^{2\pi}
     H_\Gamma(d_1,\alpha)H_\Gamma(d_2,\beta)
     H_\Gamma(d_1+d_2,\alpha+\beta)\,d\alpha\,d\beta.
\]
The two relative angles are correlated through the third pair; in general,
\[
  J_\Gamma(d_1,d_2)\ne
  K_\Gamma(d_1)K_\Gamma(d_2)K_\Gamma(d_1+d_2).
\]
The latter product, used by the starter's three-ion routine, is an angular
decorrelation approximation and is not the exact canonical angular integral.

The radial powers after this ordering are
\[
  e^{(6-6\Gamma)y+(4-3\Gamma)d_1+(2-\Gamma)d_2}.
\]
With \(s=L-d_1-d_2\), define
\[
  I_3(L,\Gamma)=
  \int_{d_1,d_2\ge0\atop d_1+d_2\le L}
  J_\Gamma(d_1,d_2)e^{(4-3\Gamma)d_1+(2-\Gamma)d_2}
  E(6-6\Gamma,s)\,dd_1\,dd_2,
\]
\[
  B_3(L,\Gamma)=
  \int_{d_1,d_2\ge0\atop d_1+d_2\le L}
  J_\Gamma(d_1,d_2)e^{(4-3\Gamma)d_1+(2-\Gamma)d_2}
  e^{(6-6\Gamma)s}\,dd_1\,dd_2.
\]
Again, the boundary of the triangular domain has zero inner-length factor,
so \(I_3'=B_3\). The exact finite-cell coefficient is
\[
  \boxed{
  \phi_3(L,\Gamma)=
  \frac{1-e^{-2L}}{6}\frac{B_3(L,\Gamma)}{I_3(L,\Gamma)}
  }.
\]

## Coupling fit and prediction contract

For a calibration record \(k\), evaluate the appropriate exact finite-cell
formula at
\[
  L_k=\ln(R_k/a_k)=\ln(\texttt{radius\_ratio}_k),
  \qquad \Gamma_k=u_k g.
\]
The common reference coupling is the bounded weighted least-squares (Gaussian
maximum-likelihood) estimate
\[
  \hat g=\underset{0.7\le g\le1.4}{\arg\min}
  \sum_k\left[
    \frac{\phi_{N_k}(L_k,u_k g)-\texttt{value}_k}
         {\texttt{sigma}_k}
  \right]^2.
\]
The calibration contains no \(N=3\) observations, so the fitted \(g\) is
shared from the (N=1,2) records and then used for all requested ion counts.
For each prediction input, return the corresponding 
\(\phi_N(\ln(\texttt{radius\_ratio}),u\hat g)) in input order. The result
must be a finite one-dimensional NumPy array. The absolute `disk_radius`
does not enter after nondimensionalization; it should still be accepted as a
public input field.
