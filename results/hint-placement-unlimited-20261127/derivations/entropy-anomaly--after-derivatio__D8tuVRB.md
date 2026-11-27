# Derivation audit

This note records the equations and assumptions for the requested observable. It is
an analytic specification for a later implementation; it does not alter the public
input schema or the starter implementation.

## 1. Notation and the finite-mass process

Write

\[
 \theta(x)=T_0[1+c\cos(kx)],\qquad
 T_s(x)=a_s\theta(x),\qquad a_s=1+s b,
\]

where (T_0) is `temperature`, (c) is `contrast`, (k) is
`wavenumber`, and (b) is `bath_contrast`. Let (f) denote the unknown
common friction, (r) denote `drag_ratio`, and let (\beta) denote
`magnetic`. For contact (s), define

\[
 \gamma_{x,s}=f d_s,\qquad \gamma_{y,s}=frd_s,
 \qquad
 K_s=\begin{pmatrix}\gamma_{x,s}&-\beta\\
                         \beta&\gamma_{y,s}\end{pmatrix}.
\]

For the original two-contact apparatus, (s\in\{-1,+1\}) and (d_s=1).
For the cyclic apparatus, (s\in\{-1,0,+1\}) and

\[
 d_s=1+s\,\texttt{contact\_drag\_contrast}.
\]

Let (F=(F_x,F_y)) be the two constant forces. The velocity equation is

\[
 m\,dV=(F-K_sV)\,dt
       +\sqrt{2T_s(x)\,\Gamma_s}\,dW,
 \qquad
 \Gamma_s=\operatorname{diag}(\gamma_{x,s},\gamma_{y,s}),
\]

with (dX=V_xdt), (dY=V_ydt). The square is a torus, so all (x)-dependent
quantities are (2\pi)-periodic. There is no (y)-dependence.

Use a column-vector generator (Q) for the contact chain, so that a contact
density vector (p) evolves as (\dot p=Qp). The rates in (Q) use the
control `switch_rate` (q); the physical contact generator is (Q/m).

For two contacts,

\[
 Q=q\begin{pmatrix}-1&1\\1&-1\end{pmatrix},
 \qquad \pi=(1/2,1/2)^T.
\]

For three contacts, with labels ordered ((-1,0,+1)),

\[
 Q_{s+1,s}=q(1+u),\quad Q_{s-1,s}=q(1-u),\quad
 Q_{s,s}=-2q,
\]

with cyclic indices and (u=\texttt{valve\_cycle}). Its stationary vector is
\(\pi=(1/3,1/3,1/3)^T), even when (u\ne0). The chain is independent of
position, velocity, and Wiener increments.

If (p_s(x,v)) is the stationary density after integrating out the uniform
coordinate (y), the stationary Kramers equation is

\[
0=-v_x\partial_xp_s
  -\frac1m\nabla_v\!\cdot[(F-K_sv)p_s]
  +\frac1{m^2}\nabla_v\!\cdot[T_s(x)\Gamma_s\nabla_vp_s]
  +\frac1m\sum_rQ_{sr}p_r.
\]

The order of operations is important: this joint process is first brought to
stationarity at fixed positive (m), then the records are formed, and only then
is (m\to0) taken with every control value, including (q), fixed.

## 2. Exact calorimeter rate and the matched subtraction

For a smooth detector weight (w(x)), Stratonovich-to-Itô conversion gives,
at any positive mass,

\[
 \begin{split}
 A_m^w
 &=\left\langle\frac{dS_{\rm detector}}{dt}\right\rangle\\
 &=\sum_s\int_0^{2\pi}\!dx\,w(x)
   \left[
   \frac{\gamma_{x,s}}{T_s(x)}M_{s,20}(x)
  +\frac{\gamma_{y,s}}{T_s(x)}M_{s,02}(x)
  -\frac{\gamma_{x,s}+\gamma_{y,s}}{m}\,M_{s,00}(x)
   \right],
 \end{split}
\]

where

\[
 M_{s,pn}(x)=\int v_x^pv_y^n p_s(x,v)\,d^2v.
\]

The (-\gamma_i/m) terms are the quadratic-variation terms from the
Stratonovich heat record. The detector weight causes no additional derivative
term: (x) has finite variation at fixed (m), while the Wiener noise acts on
velocity. The residence is

\[
 R_m=\sum_s\int_0^{2\pi}w(x)M_{s,00}(x)\,dx.
\]

The matched background has (F=0), (c=0), and all other settings unchanged.
Its entropy rate is (B_m), with (w=1). The required prediction is exactly

\[
 \boxed{\mathcal E_w=lim_{m\downarrow0}\left(A_m^w-B_mR_m\right)}.
\]

This is not the entropy rate of a process with the valve removed or with a
different contact rate.

## 3. Fast velocity/contact moment hierarchy

Introduce (u_v=\sqrt m,v). Then

\[
 dx=\frac{u_{v,x}}{\sqrt m}dt,
 \qquad
 du_v=\left(\frac F{\sqrt m}-\frac{K_su_v}{m}\right)dt
       +\sqrt{\frac{2T_s(x)\Gamma_s}{m}}dW.
\]

For a moment of total degree (d=p+n), define the fast linear operator

\[
 (\mathcal A_{pn}z)_{s,pn}
 =\sum_rQ_{sr}z_{r,pn}
 -(p\gamma_{x,s}+n\gamma_{y,s})z_{s,pn}
 +p\beta z_{s,p-1,n+1}
 -n\beta z_{s,p+1,n-1}.
\]

The moment equation contains, in addition, the force sources

\[
 pF_xz_{s,p-1,n}+nF_yz_{s,p,n-1},
\]

the spatial transport term (-\partial_x z_{s,p+1,n}), and the thermal sources

\[
 p(p-1)\gamma_{x,s}T_s(x)z_{s,p-2,n}
 +n(n-1)\gamma_{y,s}T_s(x)z_{s,p,n-2}.
\]

The leading even fast moments can therefore be computed recursively. Let
(C_{s,00}=\pi_s), and for even (p+n>0) solve

\[
 \mathcal A_{pn}C_{pn}
 +p(p-1)\gamma_x a_s C_{p-2,n}
 +n(n-1)\gamma_y a_s C_{p,n-2}=0,
\]

with the magnetic couplings included in (mathcal A_{pn}). Odd leading
moments vanish. The leading physical moments are

\[
 U^{(0)}_{s,pn}(x)=
 \begin{cases}
   \rho(x)\pi_s,&p+n=0,\\
   \rho(x)\theta(x)^{(p+n)/2}C_{s,pn},&p+n>0\text{ even},
 \end{cases}
\]

where rho is the leading stationary (x)-density normalized by
(\int_0^{2\pi}\rho(x)dx=1). Moments of the original velocity have the
expansion

\[
 M_{s,pn}^{(m)}
 =m^{-(p+n)/2}U^{(0)}_{s,pn}
  +m^{-(p+n-1)/2}U^{(1)}_{s,pn}+\cdots.
\]

Only moments through degree four are needed for the finite entropy correction:
degree two for the leading spatial dynamics, degrees one and three for the
first odd correction, and degree two again for the finite correction.

## 4. Limiting stationary position density

The degree-one hierarchy gives the effective (x)-flux. In block notation let
(\mathcal A_1) act on the two first moments ((M_{10},M_{01})), let (P_x)
sum the (M_{10}) component over contacts, and define (b_F) as the force
source with entries (F_x\pi_s) and (F_y\pi_s). Let (c_2) be the degree-two
source vector whose entries are (C_{s,20}) in the (M_{10}) equation and
(C_{s,11}) in the (M_{01}) equation. Then

\[
 V_x=-P_x\mathcal A_1^{-1}b_F,
 \qquad
 D_x=-P_x\mathcal A_1^{-1}c_2,
\]

and the stationary flux is

\[
 j_x=V_x\rho(x)-D_x\,\partial_x[\theta(x)\rho(x)].
\]

The normalized periodic solution is determined by

\[
 \partial_xj_x=0,
 \qquad \int_0^{2\pi}\rho(x)dx=1.
\]

The magnetic field can make (F_y) contribute to (V_x), but it does no work
directly. The leading residence used by a detector is

\[
 R_0=\int_0^{2\pi}w(x)\rho(x)dx,
\]

with (w=1) when `detector_phase` is absent and

\[
 w(x)=\frac{1+\cos(kx-\texttt{detector\_phase})}{2}
\]

otherwise.

## 5. Finite entropy correction after background cancellation

For odd degrees one and three, solve the first correction (H_{pn}=U^{(1)}_{pn})
from

\[
 \mathcal A_{pn}H_{pn}
 +pF_xU^{(0)}_{p-1,n}+nF_yU^{(0)}_{p,n-1}
 -\partial_xU^{(0)}_{p+1,n}=0.
\]

The degree-two particular correction (K_{pn}) is then obtained from

\[
 \mathcal A_{pn}K_{pn}
 +pF_xH_{p-1,n}+nF_yH_{p,n-1}
 -\partial_xH_{p+1,n}=0,
 \qquad p+n=2.
\]

The full degree-two correction also contains a term generated by the unknown
order-(m) correction to rho. That term is not needed separately: it is
exactly the term canceled by using the *actual* finite-(m) residence (R_m) in
the background subtraction.

Define the leading switched-contact entropy coefficient

\[
 \lambda=\sum_s\left[
   \frac{\gamma_{x,s}C_{s,20}}{a_s}
  +\frac{\gamma_{y,s}C_{s,02}}{a_s}
  -(\gamma_{x,s}+\gamma_{y,s})\pi_s
 \right].
\]

The leading calorimeter rate is (\lambda R_m/m). In the matched background,
the spatial profile is uniform and the force is zero. After rescaling velocity
by (sqrt m), that background stationary velocity/contact law has no remaining
(m)-dependence, so (B_m=\lambda/m) exactly (the magnetic coupling and contact
drag asymmetry are already included in (C)). Consequently,

\[
 A_m^w=\frac{\lambda}{m}R_m
 +\int_0^{2\pi}w(x)\,\ell_0(x)dx+o(1),
\]

where

\[
 \ell_0(x)=\sum_s\left[
   \frac{\gamma_{x,s}K_{s,20}(x)}{T_s(x)}
  +\frac{\gamma_{y,s}K_{s,02}(x)}{T_s(x)}
 \right].
\]

Therefore the requested limiting prediction is

\[
 \boxed{\mathcal E_w=\int_0^{2\pi}w(x)\,\ell_0(x)dx.}
\]

This form permits either sign for a detector region. With (w=1), it is the
unweighted excess. A uniform, force-free first preparation gives zero excess,
as it must, because it is its own matched background.

## 6. Calibration and friction identification

The calibration file contains 192 records, each with exact input settings, a
measured unweighted value, and an independent Gaussian uncertainty. Every record
has `bath_contrast=0`, `magnetic=0`, no detector phase, and uses the original
two-contact apparatus; the common reported standard deviation is
`0.015887380700169502`.

With bath contrast zero in this two-contact calibration, the two contact labels
have identical temperature and drag dynamics. The contact chain therefore
decouples from the particle. Since both the overdamped drift and diffusion
coefficients scale as (1/f), the limiting calibration prediction has the form

\[
 \Phi_j(f)=\frac{\Phi_j(1)}{f}.
\]

The Gaussian fit is the constrained one-parameter weighted least-squares
problem

\[
 \widehat f=\arg\min_{0.7\le f\le1.6}
 \sum_{j=1}^{192}
 \frac{[\Phi_j(f)-y_j]^2}{\sigma_j^2}.
\]

No calibration uncertainty is added to a prediction after this fit; the fitted
common friction is used for every requested experiment and its matched
background.

## 7. Assumptions that must remain fixed

* The contact chain is externally prescribed, stationary, and independent of
  the particle. Valve jumps do not alter position or velocity and carry no
  particle calorimeter increment or valve-operating entropy.
* The only bath heat counted is the particle heat in the stated Stratonovich
  record. Heat used to maintain spatial temperature profiles is excluded.
* Position and velocity are continuous across contact changes. There is no
  switching impulse, extra potential, or mechanical force.
* The (y)-position is uniform on its period and is integrated out; all
  normalization is over the full (x,y) torus, with the reduced (x)-density
  normalized as above.
* The stationary finite-(m) measurement precedes the small-mass limit, and
  the valve control (q) is held fixed while its physical rate remains (q/m).
* The background keeps friction, anisotropy, magnetic field, temperature,
  bath contrast, switch control, and (when present) cyclic-valve and contact-drag
  settings unchanged. Only force and spatial temperature contrast are replaced
  as specified.
