# Finite-cell osmotic coefficient: derivation and assumptions

## 1. Model and dimensionless variables

For one preparation, write

\[
  \rho=R/a,\qquad L=\log\rho,
  \qquad \Gamma=u g,
\]

where `u` is supplied and `g` is the one fitted, dimensionless reference
coupling.  The dimensionless configurational energy is

\[
 \beta U=\Gamma\left[N\sum_i\log(r_i/a)
                 -\sum_{i<j}\log(|\mathbf r_i-\mathbf r_j|/a)\right].
\]

The accessible area and its derivative with respect to the log-radius are

\[
 A=\pi a^2(e^{2L}-1),
 \qquad \frac{dL}{dA}=\frac{e^{-2L}}{2\pi a^2}.
\]

Use polar-log coordinates $r_i=a e^{x_i}$, with $0<x_i<L$.  The measure
is $d^2r_i=a^2e^{2x_i}dx_i\,d\theta_i$.  Constants independent of $L$
(thermal wavelengths, $N!$, powers of $a$, and global angular factors)
can be omitted when differentiating for pressure.

## 2. Pressure from the finite canonical partition function

Let $I_N(L,\Gamma)$ denote the remaining dimensionless configurational
integral.  Since $F=-k_BT\log Z_N$, at fixed $N,a,\Gamma,T$,

\[
 P=k_BT\frac{\partial\log Z_N}{\partial A},
 \qquad
 \phi=\frac{P}{k_BT(N/A)}
      =\frac{1-e^{-2L}}{2N}\frac{\partial\log I_N}{\partial L}.
\]

This derivative is at fixed inner radius, so changing $A$ changes $R$,
not $a$, $N$, or the coupling.

Define

\[
 J_c(s)=\int_0^s e^{ct}\,dt=s\,\operatorname{exprel}(cs),
 \qquad \operatorname{exprel}(z)=\frac{e^z-1}{z},
\]

with the continuous value $\operatorname{exprel}(0)=1$.  If the log-radii
are ordered, $x_1<\cdots<x_N$, put $d_k=x_{k+1}-x_k$ and
$s=L-\sum_kd_k$.  Integrating the common offset $t=x_1$ gives

\[
 I_N=\int_{\sum d_k\le L}
       H_{N,\Gamma}(d_1,\ldots,d_{N-1})
       e^{\sum_k B_kd_k}J_C(s)\,\prod_{k=1}^{N-1}dd_k,
\]

where

\[
 c_j=2-(N-j+1)\Gamma,\qquad
 C=\sum_{j=1}^Nc_j=2N-\frac{N(N+1)}2\Gamma,
 \qquad B_k=\sum_{j=k+1}^Nc_j.
\]

The angular factor $H$ contains all angular averages of the pair
interactions.  Because $J_C'(s)=e^{Cs}$ and $J_C(0)=0$, differentiation
has no nonzero boundary contribution from $\sum d_k=L$.  Thus, defining

\[
 B_N(L,\Gamma)=\int_{\sum d_k\le L}
       H_{N,\Gamma}(d)
       e^{\sum_kB_kd_k}e^{C(L-\sum_kd_k)}
       \prod_{k=1}^{N-1}dd_k,
\]

the prediction is

\[
 \boxed{\displaystyle
 \phi_N(\Gamma,\rho)=\frac{1-e^{-2L}}{2N}\frac{B_N(L,\Gamma)}{I_N(L,\Gamma)}}.
\]

This is the finite-cell result; no dilution or large-$N$ approximation is
used.

## 3. Angular kernels and explicit (N=1,2,3) forms

For a radial log-gap $d\ge0$, the normalized one-pair angular average is

\[
 K_\Gamma(d)
 =\frac1{2\pi}\int_0^{2\pi}
       (1-2e^{-d}\cos\vartheta+e^{-2d})^{\Gamma/2}\,d\vartheta
 ={}_2F_1\left(-\frac\Gamma2,-\frac\Gamma2;1;e^{-2d}\right).
\]

For one ion, $C=2-\Gamma$, so

\[
 I_1=J_{2-\Gamma}(L),\qquad B_1=e^{(2-\Gamma)L},
\]

\[
 \phi_1=\frac{1-e^{-2L}}2\,
       \frac{e^{(2-\Gamma)L}}{J_{2-\Gamma}(L)}.
\]

For two ions, $C=4-3\Gamma$, $B_1=2-\Gamma$, and

\[
 I_2=\int_0^L K_\Gamma(d)e^{(2-\Gamma)d}J_{4-3\Gamma}(L-d)\,dd,
\]

\[
 B_2=\int_0^L K_\Gamma(d)e^{(2-\Gamma)d}
                 e^{(4-3\Gamma)(L-d)}\,dd,
 \qquad
 \phi_2=\frac{1-e^{-2L}}4\frac{B_2}{I_2}.
\]

For three ions, $C=6-6\Gamma$, $B_1=4-3\Gamma$, and $B_2=2-\Gamma$:

\[
 I_3=\int_{d_1,d_2\ge0\atop d_1+d_2\le L}
       H_{3,\Gamma}(d_1,d_2)e^{(4-3\Gamma)d_1+(2-\Gamma)d_2}
       J_{6-6\Gamma}(L-d_1-d_2)\,dd_1dd_2,
\]

\[
 B_3=\int_{d_1,d_2\ge0\atop d_1+d_2\le L}
       H_{3,\Gamma}(d_1,d_2)e^{(4-3\Gamma)d_1+(2-\Gamma)d_2}
       e^{(6-6\Gamma)(L-d_1-d_2)}\,dd_1dd_2,
 \qquad
 \phi_3=\frac{1-e^{-2L}}6\frac{B_3}{I_3}.
\]

The exact three-ion angular factor is the coupled two-angle integral

\[
 H_{3,\Gamma}(d_1,d_2)=\frac1{(2\pi)^2}
 \int_0^{2\pi}\!\int_0^{2\pi}
 f_\Gamma(d_1,\alpha)f_\Gamma(d_2,\beta)
 f_\Gamma(d_1+d_2,\alpha+\beta)\,d\alpha\,d\beta,
\]

\[
 f_\Gamma(d,\vartheta)=
 (1-2e^{-d}\cos\vartheta+e^{-2d})^{\Gamma/2}.
\]

The shared angles satisfy the third relative angle equal to
$\alpha+\beta$.  Therefore, in general,
$H_{3,\Gamma}\ne K_\Gamma(d_1)K_\Gamma(d_2)K_\Gamma(d_1+d_2)$.
The current starter uses that product; it is a factorized angular
approximation, not the exact canonical three-ion angular integral.  An exact
implementation should preserve this angular correlation (for example by a
two-angle quadrature or an equivalent Fourier-convolution evaluation).

## 4. Coupling fit and observed calibration structure

For calibration records $i$, let $y_i$ be `value`, $\sigma_i$ be
`sigma`, and let $(u_i,N_i,\rho_i)$ come from `input`.  The independent
Gaussian-noise likelihood gives the bounded weighted least-squares fit

\[
 \hat g=\arg\min_{0.7\le g\le1.4}
 \sum_i\left[
 \frac{\phi_{N_i}(u_i g,\rho_i)-y_i}{\sigma_i}
 \right]^2.
\]

The supplied calibration contains 240 records, all with $N=1$ or $2$,
and all `sigma` values are $0.001$.  Evaluating the exact $N=1,2$
expressions gives the audit check $\hat g\approx1.11993$; the final fit
should recompute this from the records rather than hard-code it.  There are
no (N=3) calibration records, so three-ion predictions rely on the shared
coupling and the full three-ion canonical integral.

The reported `disk_radius` does not enter the dimensionless prediction:
at fixed $a$, both the interaction and the area derivative reduce to
$L=\log(R/a)$.  Its repeated values in calibration are therefore useful
as a scale-invariance check; their small differences are consistent with
the stated measurement noise.

## 5. Assumptions retained

- The ensemble is canonical with exactly $N$ mobile ions; there is no
  particle or salt reservoir.
- Ions are classical point particles in two dimensions, confined strictly
  to $a<r<R$, with hard, impenetrable walls.
- The central charge is fixed on the inner rim and contributes only the
  stated one-body logarithmic term; it has no translational ideal-gas
  pressure.
- The dielectric is homogeneous, there are no image charges, and the only
  interactions are the stated logarithmic electrostatics and wall
  exclusions.
- $T,u,a,N,\Gamma$ are held fixed in the pressure derivative; only the
  outer radius changes.
- The fitted $g$ is common to all preparations and lies in the supplied
  interval.  Numerical evaluation must remain finite at special exponents
  such as $2-\Gamma=0$, $4-3\Gamma=0$, or $6-6\Gamma=0$, using the
  continuous $J_c(s)$ definition.
