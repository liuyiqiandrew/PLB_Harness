# Governing derivation and assumptions

This note records the equations used to derive the requested predictions. It
does not change the public inputs, calibration data, or starter implementation.

## Notation and sign convention

Let

\[
r=(x,y)^T,\quad v=\dot r, \quad K=\operatorname{diag}(k_x,k_y),\quad
J=\begin{pmatrix}0&1\\-1&0\end{pmatrix}.
\]

With this choice, v cross (B zhat) = B J v and
\(xv_y-yv_x=r^T Jv\). All covariances below are ordinary ensemble
covariances; the means are zero for the harmonic preparation.

The finite-mass harmonic equations are

\[
 dr=v\,dt,
\]
\[
 m\,dv=(-Kr-\gamma v+B Jv+f)\,dt+\sqrt{2\gamma T}\,dW,
\]
\[
 df=-(f+\zeta v)\,dt/\tau
       +\sqrt{2\zeta T_b}\,dZ/\tau .
\]

The two Wiener processes are independent. In particular, the retained force
is a continuous state variable, not an independently redrawn force at an
observation time.

## Harmonic preparation with fixed contact time

Define the magnetic mobility

\[
 M=(\gamma I-BJ)^{-1}
   =\frac{\gamma I+BJ}{\gamma^2+B^2}.
\]

Taking m -> 0 while holding tau fixed gives the coupled Itô system

\[
 dr=M(-Kr+f)\,dt+\sqrt{2\gamma T}\,M\,dW,
\]
\[
 df=\frac{-f-\zeta M(-Kr+f)}{\tau}\,dt
 -\frac{\zeta\sqrt{2\gamma T}}{\tau}M\,dW
 +\frac{\sqrt{2\zeta T_b}}{\tau}\,dZ .
\]

For X=(r,f)^T, this is dX=A X dt+G dWcal, where

\[
A=\begin{pmatrix}
 -MK & M\\
 (\zeta/\tau)MK & -I/\tau-(\zeta/\tau)M
\end{pmatrix},
\quad
G=\begin{pmatrix}
 \sqrt{2\gamma T}M&0\\
 -(\zeta/\tau)\sqrt{2\gamma T}M&
 \sqrt{2\zeta T_b}\,I/\tau
\end{pmatrix}.
\]

Put Q=GG^T. The prepared covariance is

\[
 S_0=\begin{pmatrix}C_0&0\\0&(\zeta T_b/\tau)I\end{pmatrix},
\quad C_0=\text{initial_covariance},
\]

because the three initial vectors are mutually independent. The stationary
covariance S_infty solves the Lyapunov equation

\[
 AS_\infty+S_\infty A^T+Q=0,
\]

and the finite-time covariance is

\[
 S(t)=S_\infty+e^{At}(S_0-S_\infty)e^{A^Tt}.
\]

If P=[I 0] selects position, the requested position readouts are

\[
 E[rr^T]=P S(t)P^T,
\]

so xx, xy, and yy select its entries (with xy equal to the symmetric
off-diagonal entry).

### Area readout at fixed contact time

The overdamped position equation alone does not capture the complete limit of
the finite-mass area. The fast velocity layer leaves a magnetic thermal term.
Let A_r=PA, and define the symmetric matrix

\[
 W=\operatorname{sym}\left(P^T J A_r\right),
 \qquad \operatorname{sym}(H)=\tfrac12(H+H^T).
\]

Then the area limit is

\[
 \boxed{
 E\left[\int_0^t r^T Jv\,ds\right]
 =\int_0^t \operatorname{tr}(W S(s))\,ds
   +t\,T\operatorname{tr}(JM). }
\]

The last term is zero at zero field. It is required because the observable is
formed at finite mass before taking the limit; simply replacing v dt by the
overdamped drift omits this fast-layer contribution. The antisymmetry of J
makes the Itô/Stratonovich correction of the reduced position integral vanish,
but does not remove the finite-mass velocity-layer term.

When zeta=0, the force state is absent and the same formulas reduce to the
two-dimensional position system with drift -MKr and diffusion matrix
gamma T M M^T in the convention dr=b dt+sqrt(2D)dW.

## Harmonic preparation with inertial-scale contact relaxation

If memory_mass_ratio is present, write rho=memory_mass_ratio and set
tau=m rho before taking the limit. Both v and f are then fast. The slow
position equation is

\[
 dr=-M_\rho K r\,dt+\sqrt{2D_\rho}\,dW_\mathrm{eff},
\]

where

\[
 M_\rho=((\gamma+\zeta)I-BJ)^{-1},
 \qquad
 D_\rho=(\gamma T+\zeta T_b)M_\rho M_\rho^T.
\]

The initial force covariance is still used at every finite mass,
Cov(f_0)=zeta T_b/(m rho) I, but its fast boundary layer does not change the
limiting position at fixed positive observation time.

For C_r(0)=C_0, let C_{r,infty} solve

\[
 (-M_\rho K)C_{r,\infty}+C_{r,\infty}(-M_\rho K)^T+2D_\rho=0.
\]

Then

\[
 C_r(t)=C_{r,\infty}
 +e^{-M_\rho Kt}(C_0-C_{r,\infty})e^{-K M_\rho^Tt},
\]

and its entries give xx, xy, and yy.

### Fast-layer area term for tau=m rho

For the area, retain the fast state

\[
 q=(v,\sqrt\rho f)^T.
\]

On fast time u=t/m, its conditional, fixed-position OU matrix and noise
covariance are

\[
 F_\rho=
 \begin{pmatrix}
 -\gamma I+BJ&I/\sqrt\rho\\
 -\zeta I/\sqrt\rho&-I/\rho
 \end{pmatrix},
\quad
 Q_\rho=\operatorname{diag}(2\gamma T I,\,2\zeta T_b I/\rho).
\]

Let S_q solve F_rho S_q+S_q F_rho^T+Q_rho=0, and define the
integrated fast correlation

\[
 H_q=-S_qF_\rho^{-T}.
\]

The limiting area is the slow reduced area plus

\[
 t\,\omega_\rho,\qquad
 \omega_\rho=(H_q)_{12}-(H_q)_{21},
\]

where the displayed indices refer to the two velocity components. For
zeta=0, this reduces to T tr(J M_rho), providing a useful sign check. The
slow part is obtained from the position drift A_r=-M_rho K:

\[
 \int_0^t \operatorname{tr}\left(
 \operatorname{sym}(J A_r)C_r(s)\right)ds.
\]

## Calibration and fitted friction

Calibration uses only B=0 and zeta=0, so the contact and all magnetic
fast corrections disappear. The exact calibration predictions are

\[
 E[x^2]=\frac{T}{k_x}+\left(C_{0,xx}-\frac{T}{k_x}\right)e^{-2k_xt/\gamma},
\]
\[
 E[xy]=C_{0,xy}e^{-(k_x+k_y)t/\gamma},
\]
\[
 E[y^2]=\frac{T}{k_y}+\left(C_{0,yy}-\frac{T}{k_y}\right)e^{-2k_yt/\gamma},
\]
\[
 E\left[\int_0^t(xv_y-yv_x)ds\right]
 =\frac{k_x-k_y}{k_x+k_y}C_{0,xy}
   \left(1-e^{-(k_x+k_y)t/\gamma}\right).
\]

The common friction is fitted by the one-parameter weighted least-squares
objective

\[
 \chi^2(\gamma)=\sum_i
 \left(\frac{\widehat y_i(\gamma)-y_i}{\sigma_i}\right)^2,
 \qquad 0.5\leq\gamma\leq1.5,
\]

with the supplied sigma_i treated as fixed, independent uncertainties. The
data contain 96 records: all have field zero, memory drag zero, and
sigma=0.0006; they span six times, two temperatures, two stiffness pairs,
two initial covariances, and all four readouts. A direct evaluation of these
equations gives a consistency estimate gamma approximately 0.80043 with
chi^2/(96-1) approximately 0.866; the model should still perform the specified
fit and store the fitted value as friction.

## Periodic channel: small-mass stationary reduction

For geometry="periodic_channel", there is no harmonic trap. Set

\[
 B(x)=B_0+B_1\cos(x+\phi),\quad B'(x)=-B_1\sin(x+\phi),
\]
\[
 F(x)=\begin{pmatrix}
 V\sin x\\ F_y\cos(x+\phi_y)
 \end{pmatrix},
\]

where V=potential_height, F_y=transverse_drive, and phi_y=drive_phase. The
x-force is -partial_x[V cos x]=V sin x. The magnetic force is evaluated locally
at the current x and does no work.

The contact time is always tau=m rho in this geometry. At each fixed position,
use the fast OU system q=(v,sqrt(rho) f) above with gamma,T,B replaced by
their local/channel values. For an isotropic fluid, its effective mobility and
longitudinal diffusion are

\[
 M(x)=((\gamma+\zeta)I-B(x)J)^{-1},
 \qquad
 D(x)=\big(\gamma T+\zeta T_b\big)M(x)M(x)^T.
\]

Because B varies with position, eliminating the fast variables also produces
a noise-induced drift. It must be retained along with M(x)F(x). It is
obtained from the fast OU covariance/cell problem. For this linear system, if
S_q(x) is the local fast covariance, the correction can be written as the
derivative of the local force-response map contracted with the local fast
covariance; equivalently, with the standard cell solution R(x),

\[
 b(x)=\mathcal R(x)F(x)+\beta(x),\qquad
 \beta(x)=\partial_B\mathcal R(x)\,c(x),
\]

where R maps a constant mechanical force to the mean velocity and c(x) is the
velocity-column cross-covariance generated by the fast OU process. With
q=(v,sqrt(rho) f), the explicit no-valve evaluation is

\[
 \mathcal R=M(x),\qquad
 \partial_B\mathcal R=M(x)J M(x),
\]
\[
 c=\operatorname{Cov}(v,v_x)
   +\sqrt{\zeta\rho}\operatorname{Cov}(\sqrt\rho f,v_x).
\]

Thus beta=(MJM)c. This is the same cell problem as taking the finite-mass
stationary ensemble first; it is not an optional equilibrium correction.

Only the x marginal is needed for the stationary detector. Its density solves
the periodic Fokker--Planck equation

\[
 \partial_t p=-\partial_x\big(b_x(x)p\big)
                 +\partial_x^2\big(D_{xx}(x)p\big),
 \quad p(x+2\pi)=p(x),\quad \int_0^{2\pi}p(x)dx=1.
\]

The stationary solution may carry a constant probability current; zero current
must not be imposed unless it follows from the actual coefficients. The
stationary density harmonic is

\[
 \langle h_n\rangle=\int_0^{2\pi}p(x)h_n(x)dx,\quad
 h_n(x)=\cos(nx)\ \text{or}\ \sin(nx),
\]

with n=density_harmonic. The velocity, contact state, and unbounded y
coordinate have already been averaged in constructing the cell coefficients;
choosing one period only fixes normalization.

## Valve and directional reservoirs

With a valve state s in {-1,+1}, define

\[
 \gamma_s=\gamma(1+s a_g),\qquad
 T_s=T(1+s a_T),\qquad
 \lambda=\text{valve_rate}.
\]

The finite-mass switching hazard is lambda/m, so on fast time the two-state
Markov chain switches at rate lambda. Switching leaves r,v,f unchanged. At
fixed x, the fast OU matrix in state s is

\[
 F_s=\begin{pmatrix}
 -\gamma_s I+B(x)J&I/\sqrt\rho\\
 -\zeta I/\sqrt\rho&-I/\rho
 \end{pmatrix}.
\]

For an isotropic fluid, its velocity-noise block is 2 gamma_s T_s I. For
directional reservoirs, set

\[
 n_1=(\cos\theta,\sin\theta)^T,\quad
 n_2=(-\sin\theta,\cos\theta)^T,
\]
\[
 \Theta=(1+a)n_1n_1^T+(1-a)n_2n_2^T,
\]

and replace that block by 2 gamma_s T_s Theta. The total drag is still
-gamma_s v; Theta changes noise strength and orientation, not the drag law.
The retained-contact block remains 2 zeta T_b I/rho.

The conditional fast covariances S_s(x) obey the coupled
Lyapunov-switching equations

\[
 F_sS_s+S_sF_s^T+Q_s+\lambda(S_{-s}-S_s)=0,\qquad s=\pm1,
\]

with equal stationary valve probabilities. For the adjoint force-response
cell, let C_s(x) be 2 by 4 and let P_v select the velocity components. It
obeys the coupled linear equations

\[
 C_sF_s+\lambda(C_{-s}-C_s)=-P_v.
\]

If p_s=1/2, then

\[
 \overline M=\sum_s p_s C_sP_v^T,\qquad
 \beta=\sum_s p_s(\partial_B C_s)S_s e_{v_x}.
\]

The unsymmetrized velocity cell tensor and the diffusion tensor are

\[
 K_{\mathrm{cell}}=\sum_s p_s C_sS_sP_v^T,\qquad
 D=\operatorname{sym}(K_{\mathrm{cell}}).
\]

The effective drift is b=overline M F+beta, with B' included through
partial_B C_s and the local B'(x) factor. This retains the valve state during
the fast reduction; replacing it by an average friction before solving these
equations is generally incorrect.

The same periodic Fokker--Planck equation then supplies the stationary density
for density readouts. All bath noises and the valve clock are independent, and
the same ordinary-fluid Wiener process continues through switches.

## Spatially weighted transverse circulation

For a circulation observable define

\[
 a(x)=\begin{cases}
 \cos(nx),&\text{quadrature=cos},\\
 \sin(nx),&\text{quadrature=sin},
 \end{cases}
 \qquad Y_t=\int_0^t a(x_s)v_y(s)\,ds.
\]

The finite-mass trajectory and unwrapped y are used; there is no reset at
period crossings or valve switches. After the fast reduction, let g(x) be the
local mean rate of this record and h(x) its half local variance rate. The
multiplicative spatial weight also contributes the cross-covariance correction
associated with the correlated x and y increments. These quantities are
obtained from the same conditional cell covariances as the channel drift;
schematically,

\[
 g=a\,b_y+a' (K_{\mathrm{cell}})_{yx},\qquad
 h=a^2D_{yy}^{\mathrm{cell}}.
\]

Here D=sym(K_cell) is used for the local variance, but the cross correction
uses the ordered cell coefficient K_cell,yx. This distinction preserves the
orientation of the original finite-mass trajectory integral.

The supplied approximation retains the conditional valve covariances and the
finite-mass mean circulation, while treating the effective longitudinal and
detector Brownian increments as independent when computing higher cumulants.
Under that stated approximation, the tilted stationary operator is

\[
 \mathcal L_\chi=\mathcal L_x+\chi g(x)+\chi^2h(x),
\]

where L_x is the forward periodic Fokker--Planck operator above. If Lambda
chi is its principal eigenvalue, then

\[
 \text{circulation_mean}=\Lambda'(0),\quad
 \text{circulation_noise}=\Lambda''(0),\quad
 \text{circulation_third}=\Lambda'''(0).
\]

Thus the second output is lim_{t to infinity} Var(Y_t)/t, not the
instantaneous variance of v_y, and the third output is the third centered
cumulant rate. The order of limits is essential: first form the stationary
finite-mass long-time cumulants, then take m -> 0 at fixed rho, valve rate,
and all other apparatus settings.

## Global assumptions and interface consequences

* The fitted parameter is only the common base friction gamma, called
  friction on the model. Temperature, fields, stiffnesses, contact
  coefficients, valve factors, anisotropy, and drives are known inputs.
* Omitted harmonic contact fields use zeta=0, tau=1, and T_b=T,
  independently for each experiment. Omitted channel valve settings use rate
  1 and zero contrasts; omitted drive and anisotropy are zero.
* Harmonic inputs use the finite-time preparation covariance exactly as given;
  channel inputs use the stationary preparation and have no time, stiffness,
  or initial-covariance fields.
* Predictions preserve input order and return a finite one-dimensional array;
  an empty experiment list returns an empty array.
* The limiting reductions assume stable positive drags/noise and positive
  diffusion, so the Lyapunov and periodic stationary problems have unique
  relevant solutions. The channel has translation invariance in y, but its
  detector depends only on the unwrapped transverse displacement, so the
  arbitrary initial y is immaterial.
