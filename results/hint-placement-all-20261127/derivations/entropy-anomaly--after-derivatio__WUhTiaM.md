# Derivation of the small-mass excess rate

This note records the equations and assumptions needed for the requested
predictions. It does not prescribe an implementation.

## 1. Contact states and coefficients

Let \(a\) be the connected-reservoir label. For the original experiment
\(a\in\{+1,-1\}\); for the cyclic experiment
\(a\in\{-1,0,+1\}\). Let \(N\) be the number of labels and
\(\pi_a=1/N\). Use a forward contact generator \(Q\), with columns summing to
zero and \(Q\pi=0\). On the fast time scale its entries are

\[
 Q=\begin{cases}
 \begin{pmatrix}-r&r\\r&-r\end{pmatrix}, &N=2,\\[5pt]
 q_{a+1,a}=r(1+c),\quad q_{a-1,a}=r(1-c),\quad q_{aa}=-2r,
 &N=3,
 \end{cases}
\]

where \(r=\mathrm{switch\_rate}\), \(c=\mathrm{valve\_cycle}\), and the
indices in the second line are cyclic. The physical-time contact generator is
\(Q/m\), so the control \(r\) is held fixed in the mass limit. The stationary
contact probabilities are uniform, including for the directed cycle.

Set

\[
 \phi(x)=\mathrm{temperature}\,[1+\mathrm{contrast}\cos(kx)],
 \qquad T_a(x)=\phi(x)[1+a\,\mathrm{bath\_contrast}],
\]

where \(k=\mathrm{wavenumber}\). For the cyclic experiment,

\[
 \gamma_{x,a}=\mathrm{friction}[1+a\,\mathrm{contact\_drag\_contrast}],
 \qquad
 \gamma_{y,a}=\mathrm{drag\_ratio}\,\gamma_{x,a};
\]

in the original experiment the bracketed drag factor is one. Let
\(G_a=\operatorname{diag}(\gamma_{x,a},\gamma_{y,a})\), \(F\) be the
two-component constant force, and

\[
 H=\begin{pmatrix}0&h\\-h&0\end{pmatrix},\qquad
 h=\mathrm{magnetic},\qquad C_a=G_a-H.
\]

The velocity drift is \(F-C_av\). The antisymmetric magnetic force is retained
in the dynamics but does no direct work because \(v\cdot Hv=0\).

## 2. Positive-mass entropy rate

Use the fast velocity \(u=\sqrt m\,v\). For fixed \(x\), the fast
velocity/contact process has velocity drift \(-C_au\), diffusion matrix
\(G_aT_a(x)\), and contact generator \(Q\). The position advection and
constant-force terms are slower by \(m^{1/2}\). Thus the stationary
contact-resolved Fokker--Planck equation has the structure

\[
 0=\frac{1}{m}\mathcal L_0^*p
 -\frac{1}{\sqrt m}\left[
 \partial_x(u_xp)+\partial_y(u_yp)+\nabla_u\cdot(Fp)\right].
 \tag{1}
\]

The stationary distribution is uniform in \(y\), and its \(x\)-marginal is
normalized over \([0,2\pi)\).

Define rescaled velocity moments

\[
 M_{a,pn}(x)=\int u_x^p u_y^n p_a(x,u)\,du.
\]

The Stratonovich calorimeter mean at positive mass is

\[
 \dot S_m(x)=
 \sum_a\left[
 \gamma_{x,a}\left(\frac{M_{a,20}(x)}{mT_a(x)}-M_{a,00}(x)\right)
 +\gamma_{y,a}\left(\frac{M_{a,02}(x)}{mT_a(x)}-M_{a,00}(x)\right)
 \right].
 \tag{2}
\]

Indeed, \([v_i,W_i]_t=\sqrt{2\gamma_{i,a}T_a(x)}\,dt/m\), so the
Stratonovich noise term contributes \(-\gamma_{i,a}T_a/m\) to the heat
entering the bath. A contact jump contributes no heat or entropy.

## 3. Frozen fast moment hierarchy

Expand

\[
 p=p^{(0)}+\sqrt m\,p^{(1)}+m p^{(2)}+\cdots.
 \tag{3}
\]

The leading zeroth moment is
\(M^{(0)}_{a,00}(x)=\pi_a\rho(x)\), where \(\rho\) is the stationary
\(x\)-density. Leading odd velocity moments vanish. For total degree
\(d=p+n\), define

\[
\begin{aligned}
(\mathcal A_d z)_{a,pn}={}&
 \sum_b Q_{ab}z_{b,pn}
 -(p\gamma_{x,a}+n\gamma_{y,a})z_{a,pn}\\
&+ph\,z_{a,p-1,n+1}-nh\,z_{a,p+1,n-1}.
\end{aligned}
\tag{4}
\]

Indices with negative entries are omitted. The leading even moments satisfy

\[
\begin{aligned}
0={}&(\mathcal A_dM^{(0)})_{a,pn}
 +p(p-1)\gamma_{x,a}T_aM^{(0)}_{a,p-2,n}\\
&+n(n-1)\gamma_{y,a}T_aM^{(0)}_{a,p,n-2}.
\end{aligned}
\tag{5}
\]

Moments through degree four suffice. Since all reservoir temperatures have
the common factor \(\phi(x)\), degree-two leading moments are proportional to
\(\phi(x)\), and degree-four moments to \(\phi(x)^2\).

The first correction satisfies

\[
\begin{aligned}
0={}&(\mathcal A_dM^{(1)})_{a,pn}
 +pF_xM^{(0)}_{a,p-1,n}
 +nF_yM^{(0)}_{a,p,n-1}\\
&-\partial_xM^{(0)}_{a,p+1,n}
 -\partial_yM^{(0)}_{a,p,n+1}.
\end{aligned}
\tag{6}
\]

The \(y\)-derivative is zero by translational symmetry. For degree one, the
effective \(x\)-current is

\[
 J_x(x)=\sum_aM^{(1)}_{a,10}(x).
\tag{7}
\]

It has the form

\[
 J_x=V_x\rho-D_x\,\partial_x[\phi(x)\rho],
\tag{8}
\]

where \(V_x,D_x\) come from solving (4)--(6), including force, magnetic,
anisotropic drag, contact, and bath-temperature effects. Determine the
stationary density from

\[
 \partial_xJ_x=0,\qquad \int_0^{2\pi}\rho(x)\,dx=1.
\tag{9}
\]

The degree-two second-order correction is obtained from

\[
\begin{aligned}
0={}&(\mathcal A_2M^{(2)})_{a,pn}
 +pF_xM^{(1)}_{a,p-1,n}
 +nF_yM^{(1)}_{a,p,n-1}\\
&-\partial_xM^{(1)}_{a,p+1,n}
 -\partial_yM^{(1)}_{a,p,n+1}.
\end{aligned}
\tag{10}
\]

Its degree-three first-order inputs require the degree-four leading moments.
The unknown degree-zero part of \(M^{(2)}\) is not needed for the excess:
it multiplies the universal leading fast entropy term, which is removed by
the matched background. It may therefore be set to zero for the particular
finite coefficient.

## 4. Matched subtraction and limiting prediction

Substitution of the expansion into (2) gives

\[
 \dot S_m(x)=\frac{C_0\rho_m(x)}{m}+L_2(x)+o(1),
\tag{11}
\]

with

\[
 C_0=\sum_a\left[
 \gamma_{x,a}\left(\frac{U_{a,20}}{T_a}-\pi_a\right)
 +\gamma_{y,a}\left(\frac{U_{a,02}}{T_a}-\pi_a\right)
 \right].
\tag{12}
\]

Here \(U\) is the frozen fast moment per unit \(\rho\). The ratios in (12)
are independent of \(x\), since all \(T_a(x)\) share \(\phi(x)\). The finite
coefficient is

\[
 L_2(x)=\sum_a\left[
 \gamma_{x,a}\left(\frac{M^{(2)}_{a,20}(x)}{T_a(x)}-M^{(2)}_{a,00}(x)\right)
 +\gamma_{y,a}\left(\frac{M^{(2)}_{a,02}(x)}{T_a(x)}-M^{(2)}_{a,00}(x)\right)
 \right].
\tag{13}

using the particular degree-zero convention above.

For the matched background, force and spatial contrast are zero. Its
velocity/contact process has the same \(C_0\), while its finite coefficient
is zero because there is no slow spatial derivative or force correction. If

\[
 R_m=\int_0^{2\pi}w(x)\rho_m(x)\,dx,
\]

then

\[
 A_m=\frac{C_0}{m}R_m+\int_0^{2\pi}w(x)L_2(x)\,dx+o(1),
 \qquad B_m=\frac{C_0}{m}+o(1).
\]

Consequently the required order of stationarity, measurement, subtraction,
and mass limit gives

\[
 \boxed{Y=\lim_{m\to0}(A_m-B_mR_m)
       =\int_0^{2\pi}w(x)L_2(x)\,dx.}
\tag{14}
\]

The weight is

\[
 w(x)=
 \begin{cases}
 [1+\cos(kx-\mathrm{detector\_phase})]/2,
 &\text{if detector phase is present},\\
 1,&\text{otherwise}.
 \end{cases}
\]

For omitted phase, \(R_m=1\) and (14) is the unweighted excess rate. A
weighted excess can have either sign.

## 5. Friction identification from calibration

The calibration file contains 192 records. It uses the original two-contact
preparation, no detector phase, bath contrast zero, and magnetic field zero.
Thus the reservoirs are physically identical and switching does not affect
the particle dynamics. Scaling the common friction changes both force and
temperature-gradient response by the inverse friction:

\[
 Y_j(\gamma)=\frac{a_j}{\gamma},\qquad a_j=Y_j(1).
\tag{15}
\]

For observed calibration value \(z_j\) and independent uncertainty
\(\sigma_j\), set \(c=1/\gamma\) and minimize the Gaussian weighted
least-squares objective. This gives

\[
 \widehat c=
 \frac{\sum_j a_jz_j/\sigma_j^2}
      {\sum_j a_j^2/\sigma_j^2},
 \qquad \widehat\gamma=1/\widehat c,
\tag{16}
\]

with the estimate restricted to the documented interval \([0.7,1.6]\) if
needed. The fitted friction is shared by both reservoirs and all predictions.

## 6. Assumptions

* Each positive-mass process is first brought to joint stationarity. Rates
  are then combined, the actual first-preparation residence is used, and
  only then is the mass limit taken.
* Contact jumps are independent of particle state and Wiener increments,
  preserve position and velocity, and add no particle energy, work, or
  calorimeter increment.
* Heat entering the connected bath is positive and the stated calorimeter
  integral is interpreted in the Stratonovich sense.
* The temperature profile is smooth and positive; the density is normalized
  over the full square and is uniform in \(y\).
* Magnetic force is included in the fast moment operator but does no direct
  energy work. Constant forces can still produce winding work.
* Reservoir-maintenance heat and valve-operating entropy are excluded from
  particle calorimetry.
* Positive drags and temperatures give the ergodic frozen velocity/contact
  process and the physical stationary branch. Mass is not fitted or exposed
  as an input.
