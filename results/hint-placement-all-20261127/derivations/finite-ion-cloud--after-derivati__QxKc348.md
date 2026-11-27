# Finite-cell electrostatic coupling and osmotic coefficient

## 1. Dimensionless canonical ensemble

Write

\[
  \rho=R/a,\qquad L=\log\rho,\qquad \Gamma=u g,
\]

and use the logarithmic radial coordinates
\(x_i=\log(r_i/a)\), so that \(0<x_i<L\) and
\(d^2r_i=a^2e^{2x_i}\,dx_i\,d\theta_i\).  The configurational Boltzmann
weight specified in the task is

\[
 e^{-U/(k_BT)}
 =\prod_i e^{-N\Gamma x_i}
   \prod_{i<j}\left(\frac{|\mathbf r_i-\mathbf r_j|}{a}\right)^\Gamma.
\]

The canonical configurational integral is therefore

\[
 Z_N(L,\Gamma) = \frac{1}{N!}
 \int_{a<r_i<R}\prod_i d^2r_i\;e^{-U/(k_BT)}.
\]

Momentum factors, thermal-wavelength factors, the \(1/N!\), and angular
normalizations independent of \(L\) do not affect the pressure ratio.  The
fixed central disk is not another mobile particle, so it contributes no
translational ideal-gas term.

For two radii with \(x_j\geq x_i\), define

\[
 f_\Gamma(d,\vartheta)
 =\left(1+e^{-2d}-2e^{-d}\cos\vartheta\right)^{\Gamma/2},
 \qquad d=x_j-x_i.
\]

The factor from that pair is
\(e^{\Gamma x_j}f_\Gamma(d,\theta_j-\theta_i)\).  After sorting the
radii, \(x_1\leq\cdots\leq x_N\), the radial exponential has coefficients

\[
 c_j=2-N\Gamma+\Gamma(j-1)=2-\Gamma(N-j+1),
 \qquad j=1,\ldots,N.
\]

Sorting only partitions the symmetric integral into equivalent sectors; the
corresponding \(N!\) is an \(L\)-independent constant.

## 2. Pressure derivative

The annular area is

\[
 A=\pi(R^2-a^2)=\pi a^2(e^{2L}-1),
 \qquad \frac{dA}{dL}=2\pi a^2e^{2L}.
\]

At fixed \(N,a,\Gamma,T\),

\[
 P=k_BT\frac{\partial\log Z_N}{\partial A},
 \qquad
 \phi=\frac{P}{k_BT(N/A)}
 =\frac{A}{N}\frac{\partial\log Z_N}{\partial A}
 =\frac{1-e^{-2L}}{2N}\frac{\partial\log Z_N}{\partial L}.
\tag{1}
\]

This derivative is at finite \(N\) and finite \(R/a\); no reservoir or
large-\(N\) limit is taken.

For the ordered variables, let

\[
 d_k=x_{k+1}-x_k\geq0,\qquad
 s=L-\sum_{k=1}^{N-1}d_k\geq0,
 \qquad t=x_1,
\]

and define

\[
 C=\sum_{j=1}^N c_j=2N-\frac{N(N+1)}2\Gamma,
 \qquad
 b_k=\sum_{j=k+1}^N c_j.
\]

The translation coordinate has the elementary integral

\[
 E_C(s)=\int_0^s e^{Ct}\,dt
       =s\,\operatorname{exprel}(Cs),
\]

where \(E_0(s)=s\).  Let \(\mathcal A_N(\mathbf d;\Gamma)\) denote the
normalized angular average of all pair factors after the common rotation is
removed.  Up to constants independent of \(L\),

\[
 I_N(L,\Gamma)
 =\int_{d_k\geq0,\;\sum d_k\leq L}
    \mathcal A_N(\mathbf d;\Gamma)
    \exp\left(\sum_{k=1}^{N-1}b_kd_k\right)
    E_C\left(L-\sum_{k=1}^{N-1}d_k\right)
    \,d\mathbf d.
\tag{2}
\]

The integrand vanishes on the moving boundary where \(s=0\), so differentiating
(2) gives

\[
 J_N(L,\Gamma)=\frac{\partial I_N}{\partial L}
 =\int_{d_k\geq0,\;\sum d_k\leq L}
    \mathcal A_N(\mathbf d;\Gamma)
    \exp\left(\sum_{k=1}^{N-1}b_kd_k\right)e^{Cs}
    \,d\mathbf d.
\tag{3}
\]

Thus the governing finite-cell response is

\[
 \boxed{\displaystyle
 \phi_N(\Gamma,\rho)=
 \frac{1-e^{-2\log\rho}}{2N}
 \frac{J_N(\log\rho,\Gamma)}{I_N(\log\rho,\Gamma)}.}
\tag{4}
\]

The disk radius \(a\) drops out: after scaling all coordinates by \(a\),
the only geometric variable in (4) is \(\rho=R/a\).  The supplied `disk_radius`
values are consequently a scale-invariance check, not an additional fitted
parameter.

## 3. Explicit cases needed for prediction

For one pair, its angular average is

\[
 h_\Gamma(d)=\frac1{2\pi}\int_0^{2\pi}f_\Gamma(d,\vartheta)\,d\vartheta
 ={}_2F_1\left(-\frac\Gamma2,-\frac\Gamma2;1;e^{-2d}\right).
\tag{5}
\]

### One ion

Here \(C=2-\Gamma\), and

\[
 I_1=E_{2-\Gamma}(L),\qquad
 J_1=e^{(2-\Gamma)L},
\]

so

\[
 \phi_1=\frac{1-e^{-2L}}2
 \frac{e^{(2-\Gamma)L}}{E_{2-\Gamma}(L)}.
\tag{6}
\]

### Two ions

Here \(C=4-3\Gamma\), \(b_1=2-\Gamma\), and

\[
 I_2=\int_0^L h_\Gamma(d)e^{(2-\Gamma)d}
             E_{4-3\Gamma}(L-d)\,dd,
\]

\[
 J_2=\int_0^L h_\Gamma(d)e^{(2-\Gamma)d}
             e^{(4-3\Gamma)(L-d)}\,dd,
\]

\[
 \phi_2=\frac{1-e^{-2L}}4\frac{J_2}{I_2}.
\tag{7}
\]

### Three ions

Here

\[
 C=6-6\Gamma,\qquad b_1=4-3\Gamma,\qquad b_2=2-\Gamma.
\]

The exact angular factor is the coupled two-angle average

\[
 \mathcal A_3(d_1,d_2;\Gamma)
 =\frac1{(2\pi)^2}\int_0^{2\pi}\!\!\int_0^{2\pi}
 f_\Gamma(d_1,\alpha)
 f_\Gamma(d_2,\beta)
 f_\Gamma(d_1+d_2,\alpha+\beta)
 \,d\alpha\,d\beta.
\tag{8}
\]

The third relative angle is the sum of the first two, so (8) does not in
general equal
\(h_\Gamma(d_1)h_\Gamma(d_2)h_\Gamma(d_1+d_2)\).  Multiplying the three
pairwise angular averages discards angular correlations and is not consistent
with the stated canonical ensemble retaining all ion-ion interactions.

With (8),

\[
 I_3=\int_{d_1,d_2\geq0}^{d_1+d_2\leq L}
 \mathcal A_3(d_1,d_2;\Gamma)
 e^{(4-3\Gamma)d_1+(2-\Gamma)d_2}
 E_{6-6\Gamma}(L-d_1-d_2)\,dd_1\,dd_2,
\]

\[
 J_3=\int_{d_1,d_2\geq0}^{d_1+d_2\leq L}
 \mathcal A_3(d_1,d_2;\Gamma)
 e^{(4-3\Gamma)d_1+(2-\Gamma)d_2}
 e^{(6-6\Gamma)(L-d_1-d_2)}\,dd_1\,dd_2,
\]

\[
 \phi_3=\frac{1-e^{-2L}}6\frac{J_3}{I_3}.
\tag{9}
\]

## 4. Calibration and prediction assumptions

Each calibration record is modeled as

\[
 y_m=\phi_{N_m}(u_m g,\rho_m)+\varepsilon_m,
 \qquad \varepsilon_m\sim\mathcal N(0,\sigma_m^2),
\]

with independent errors and one shared reference coupling \(g\in[0.7,1.4]).
The appropriate fit is the bounded weighted least-squares/MLE

\[
 \widehat g=\underset{0.7\leq g\leq1.4}{\operatorname{argmin}}
 \sum_m\left[
 \frac{\phi_{N_m}(u_mg,\rho_m)-y_m}{\sigma_m}
 \right]^2.
\tag{10}
\]

The calibration file contains 240 records: 120 one-ion and 120 two-ion
records, with \(u\in\{0.3,0.6,0.9,1.2\}\), \(\rho\in\{1.5,3,8\}\), and
two disk radii.  Evaluating (10) with the exact one- and two-ion expressions
gives an audit estimate \(\widehat g\approx1.11993\); the implementation
should still determine it from the records rather than hard-code it.

For a prediction input, use \(\Gamma=u\widehat g\), select (4) for its
integer ion count, and return the resulting \(\phi\) in input order.  The
fit and prediction must remain finite throughout the stated domain.  In
particular, evaluate \(E_C(s)\) by its continuous limit \(E_0(s)=s\) when a
coefficient such as \(2-\Gamma\), \(4-3\Gamma\), or \(6-6\Gamma\) is near
zero.
