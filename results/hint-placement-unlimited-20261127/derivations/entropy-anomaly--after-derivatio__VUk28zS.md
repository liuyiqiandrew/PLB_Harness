# Derivation of the limiting excess rate

This is the derivation for the observable in README.md. It is written in
terms of stationary Fokker--Planck moments; no implementation change is made
here.

## 1. Notation and finite-mass dynamics

Let \(L=2\pi\), let \(x\in[0,L)\) be periodic, and integrate out \(y\). The
uniform \(y\) density is \(1/L\). Write

\[
 \tau(x)=1+c\cos(kx),\qquad
 a_s=1+s b,\qquad
 \theta_s(x)=T\,a_s\tau(x),
\]

where \(T\), \(c\), \(k\), and \(b\) denote temperature, contrast, wavenumber,
and bath_contrast. Define

\[
 g_{x,s}=\begin{cases}
 \gamma,&\text{two-contact preparation},\\
 \gamma(1+s d),&\text{three-contact preparation},
 \end{cases}
 \qquad g_{y,s}=r g_{x,s},
\]

with \(r=\text{drag_ratio}\), \(d=\text{contact_drag_contrast}\), and
\(\gamma\) the one unknown common friction. The velocity drift matrix is

\[
 C_s=\begin{pmatrix}g_{x,s}&-B\\ B&g_{y,s}\end{pmatrix},
 \qquad
 m\,d v=(F-C_s v)dt+\sqrt{2\,\theta_s(x)\,\Gamma_s}\,dW,
\]

where \(F=(F_x,F_y)\), \(B=\text{magnetic}\), and
\(\Gamma_s=\operatorname{diag}(g_{x,s},g_{y,s})\). Thus the component drift
is \(F_x-g_{x,s}v_x+Bv_y\) and \(F_y-g_{y,s}v_y-Bv_x\), as specified.

Use a column convention for the contact generator \(Q\): \(Q_{rs}\) is the
rate, in control units, from contact \(s\) to contact \(r\). The physical
contact generator is \(Q/m\). For two contacts, \(Q\) has off-diagonal
entries switch_rate and stationary vector

\[
 \pi_s=1/2.
\]

For the cyclic valve, the labels are \((-1,0,+1)\), and

\[
 Q_{s+1,s}=\lambda(1+v),\qquad
 Q_{s-1,s}=\lambda(1-v),\qquad
 Q_{ss}=-2\lambda,
\]

with cyclic indices, \(\lambda=\text{switch_rate}\), and
\(v=\text{valve_cycle}\). Its stationary vector is \(\pi_s=1/3\), including
when \(v\ne0\). No term for valve entropy or valve work belongs in the
particle bath entropy.

## 2. Exact stationary moment equation

Let \(P_s(x,v;m)\) be the stationary density after the joint particle/contact
process has reached stationarity, and define the velocity moments

\[
 M^s_{pq}(x;m)=\int v_x^p v_y^q P_s(x,v;m)\,dv,
 \qquad \rho_s=M^s_{00},
\]

with \(\rho=\sum_s\rho_s\) normalized by
\(\int_0^L\rho(x)dx=1\). Since there is no \(y\)-dependence, the stationary
moment equations are

\[
\begin{aligned}
0={}&-\partial_x M_{p+1,q}
 +\frac1m\left[\mathcal A_{p+q}M_{pq}
       +pF_xM_{p-1,q}+qF_yM_{p,q-1}\right]\\
&+\frac1{m^2}\left[p(p-1)g_x\theta_sM_{p-2,q}
       +q(q-1)g_y\theta_sM_{p,q-2}\right].
\end{aligned}
\tag{1}
\]

Negative-index moments are zero. The contact index is implicit in each
vector in (1), and

\[
 (\mathcal A_d z)_{s,pq}
 = (Qz)_{s,pq}-(p g_{x,s}+q g_{y,s})z_{s,pq}
   +pBz_{s,p-1,q+1}-qBz_{s,p+1,q-1}.
\tag{2}
\]

Equation (1) is the governing equation for the small-mass expansion. It
includes the \(Q/m\) contact switching, anisotropic drag, magnetic mixing,
external forces, and position-dependent noise temperature.

## 3. Why the Stratonovich calorimeter has a singular term

For one component, the prescribed bath entropy increment is

\[
 dS_{\rm bath}=
 \frac{(g v\,dt-\sqrt{2g\theta_s}\,dW)\circ v}{\theta_s}.
\]

The only nonzero quadratic covariation needed for the conversion is

\[
 d[W,v]=\frac{\sqrt{2g\theta_s(x)}}{m}\,dt.
\]

Consequently, the stationary weighted entropy rate at finite mass is exactly

\[
 A_m[w]=\frac1m\sum_s\int_0^L w(x)\left[
 g_{x,s}\left(\frac{U^s_{20}}{\theta_s}-\rho_s\right)
 +g_{y,s}\left(\frac{U^s_{02}}{\theta_s}-\rho_s\right)
 \right]dx,
\tag{3}
\]

where \(U^s_{pq}=mM^s_{pq}\) for second moments. The stochastic integral has
zero mean after conversion; the \(-\rho_s\) terms in (3) are the
Stratonovich correction. The detector weight can simply multiply (3):
\(x\) has finite variation, so it adds no quadratic-variation term.

For the first preparation, \(w=1\) if detector_phase is absent, and otherwise

\[
 w(x)=\frac{1+\cos(kx-\phi)}2.
\]

The measured residence is

\[
 R_m=\int_0^Lw(x)\rho^{\rm first}_m(x)dx.
\]

The requested quantity is

\[
 \lim_{m\to0}\left[A_m^{\rm first}[w]-B_m R_m\right],
\tag{4}
\]

where \(B_m\) is the unweighted rate in a separately equilibrated background
with \(F=0\), \(c=0\), but with the same \(m,\gamma,r,B,T,b,\lambda\), and,
when present, \(v,d\).

## 4. Fast velocity/contact problem and effective position process

At fixed \(x\), the leading contact/velocity problem is independent of the
overall factor \(T\tau(x)\). Let \(C_{20,s},C_{11,s},C_{02,s}\) solve the
degree-two version of (2):

\[
 \mathcal A_2 C_2+N_2(\pi)=0,
\tag{5}
\]

where the nonzero noise sources are

\[
 (N_2)_{20,s}=2g_{x,s}a_s\pi_s,
 \qquad
 (N_2)_{02,s}=2g_{y,s}a_s\pi_s.
\]

The leading second moments are then

\[
 U^{(0),s}_{20}=T\tau(x)\rho(x)C_{20,s},\quad
 U^{(0),s}_{11}=T\tau(x)\rho(x)C_{11,s},\quad
 U^{(0),s}_{02}=T\tau(x)\rho(x)C_{02,s}.
\tag{6}
\]

The leading first moments are obtained from the degree-one equation. In
vector form, for each contact, with

\[
 c_s=\begin{pmatrix}C_{20,s}\\C_{11,s}\end{pmatrix},
\]

they satisfy

\[
 \mathcal A_1
 \begin{pmatrix}M^{(0)}_{10}\\M^{(0)}_{01}\end{pmatrix}
 =\partial_x\!\left[T\tau(x)\rho(x)c\right]-\pi\rho(x)F.
\tag{7}
\]

Summing the \(x\)-component over contacts gives the effective stationary
position current

\[
 J_x=u_x\rho-\mathcal D_x\,\partial_x[T\tau(x)\rho],
 \qquad \partial_xJ_x=0,
\tag{8}
\]

where

\[
 u=-\sum_s[\mathcal A_1^{-1}(\pi F)]_s,
 \qquad
 \mathcal D_x=-\sum_s[\mathcal A_1^{-1}c]_{x,s}.
\tag{9}
\]

Only \(u_x\) enters (8), but the \(y\)-force, magnetic field, and both drag
components affect it through the coupled matrices. Solve (8) with periodic
boundary conditions and \(\int_0^L\rho dx=1\). At leading order,

\[
 \rho_s(x)=\pi_s\rho(x),
 \qquad R_0=\int_0^Lw(x)\rho(x)dx.
\]

For example, with zero effective current, (8) gives
\(\rho\propto1/\tau\), not a uniform \(x\)-density. This is why the actual
detector residence must be used in the subtraction.

## 5. Cancellation of the \(1/m\) calorimetric term

Using (6) in (3), the coefficient of the apparent \(1/m\) divergence is

\[
 \Lambda=\sum_s\left[
 g_{x,s}\left(\frac{C_{20,s}}{a_s}-\pi_s\right)
 +g_{y,s}\left(\frac{C_{02,s}}{a_s}-\pi_s\right)
 \right].
\tag{10}
\]

It is independent of \(x\), because every contact temperature has the same
overall multiplier \(T\tau(x)\). Thus the first preparation has the form

\[
 A_m^{\rm first}[w]=\frac{\Lambda}{m}R_m+E[w]+o(1).
\tag{11}
\]

In the matched background, \(\tau=1\), \(F=0\), and the stationary position
density is uniform. Its fast contact/velocity problem is the same one, so

\[
 B_m=\frac{\Lambda}{m}
\tag{12}
\]

for the relevant expansion. Equations (11)--(12) show why the prescribed
order of operations and the actual first-preparation residence remove the
singular housekeeping contribution. The remaining answer is \(E[w]\). The
background need not use the first preparation's position distribution; only
its unweighted rate enters.

## 6. Finite part \(E[w]\) from the next moment hierarchy

The finite part comes from the \(O(m)\) correction to the scaled second
moments. Set \(U_2=mM_2\), and write

\[
 U_2=U_2^{(0)}+mU_2^{(1)}+\cdots.
\]

The leading fourth moments \(W_4=m^2M_4\), leading odd third moments
\(V_3=mM_3\), and \(U_2^{(1)}\) are obtained successively from

\[
\begin{aligned}
 \mathcal A_4W_4+N_4(U_2^{(0)})&=0,\\
 \mathcal A_3V_3+F_3(U_2^{(0)})+N_3(M_1^{(0)})-\partial_xW_4&=0,\\
 \mathcal A_2U_2^{(1)}+F_2(M_1^{(0)})-\partial_xV_3&=0.
\end{aligned}
\tag{13}
\]

Here \(F_d\) is the degree-\(d\) force-lowering operation from (1), and
\(N_d\) is the corresponding noise-lowering operation. The derivative in
(13) takes the \(x\)-flux member of the next moment: for the \((p,q)\) row it
is \(\partial_x V_{p+1,q}\). The temperature in every \(N_d\) is the full
\(\theta_s(x)=Ta_s\tau(x)\). The first moment \(M_1^{(0)}\) in (13) is the
solution of (7), including derivatives of \(\rho(x)\).

There is also an \(O(m)\) correction to \(M_{00}\). Its contribution to (3)
is exactly the corresponding correction to \(\Lambda R_m/m\), and is removed
by the measured residence in (4). Therefore the intrinsic finite part can be
computed with that density correction set to zero while solving (13). With
this subtraction convention,

\[
 e(x)=\sum_s\left[
 g_{x,s}\frac{U^{(1),s}_{20}(x)}{\theta_s(x)}
 +g_{y,s}\frac{U^{(1),s}_{02}(x)}{\theta_s(x)}
 \right],
 \qquad
 E[w]=\int_0^L w(x)e(x)dx.
\tag{14}
\]

Equation (14) is the limiting excess entropy rate per particle. It is not
required to be positive for a spatially restricted detector. With no detector
phase, \(w=1\), and it is the unweighted excess rate.

## 7. Calibration and friction identification

The calibration has 192 records, all with the original two-contact valve,
bath_contrast=0, magnetic=0, and no detector phase. The common friction is
identified by the weighted Gaussian least-squares objective

\[
 \widehat\gamma=\arg\min_{0.7\le\gamma\le1.6}
 \sum_j\frac{(G_j(\gamma)-y_j)^2}{\sigma_j^2},
\tag{15}
\]

where \(G_j(\gamma)\) is (14) evaluated at record \(j\). Under these
calibration restrictions, rescaling the common drag gives

\[
 G_j(\gamma)=\frac{G_j(1)}{\gamma}.
\tag{16}
\]

Thus one may fit \(\alpha=1/\gamma\) linearly:

\[
 \widehat\alpha=
 \frac{\sum_jG_j(1)y_j/\sigma_j^2}
      {\sum_jG_j(1)^2/\sigma_j^2},
 \qquad \widehat\gamma=1/\widehat\alpha,
\tag{17}
\]

with the result restricted to the allowed friction interval. As a read-only
sanity check using the inspected starter's moment equations, the records give
approximately \(\widehat\gamma=1.09936\) and a reduced residual sum of squares
of about \(0.956\) (191 degrees of freedom). This is only a calibration
cross-check; the starter's fit method remains unchanged.

## 8. Assumptions that must remain explicit

* Stationarity is reached separately for the first and matched-background
  preparations before taking \(m\to0\).
* switch_rate and all other controls are held fixed, so the physical contact
  rates are \(Q/m\) in the limit.
* Contact changes preserve \(x,v\), perform no impulse or particle work, and
  contribute no direct calorimeter increment.
* The magnetic field is included in the velocity moment operators but does no
  direct work; external forces enter the moment hierarchy and can do winding
  work on the periodic square.
* Thermal-reservoir maintenance and empty-valve operation are outside the
  particle bath calorimetry.
* The \(y\)-density is uniform over the full square, while the \(x\)-density is
  solved from the effective periodic current and need not be uniform.
* The only fitted physical parameter is the common friction \(\gamma\); mass is
  an asymptotic variable and is not a prediction input.
