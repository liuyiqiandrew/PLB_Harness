# Governing equations and limiting assumptions

## 1. Conventions

Write

\[
r=(x,y)^T,\qquad v=(v_x,v_y)^T,\qquad
K=\operatorname{diag}(k_x,k_y),
\]

and use the clockwise planar rotation matrix

\[
R=\begin{pmatrix}0&1\\-1&0\end{pmatrix}.
\]

Thus \(v\mathbin{\times}(B\hat z)=BRv\), and the mechanical area integrand is

\[
xv_y-yv_x=r^TRv.
\]

All means are zero, so the position readouts are entries of a covariance matrix.
The fitted scalar is the common ordinary-fluid friction, denoted below by
\(\gamma\).  Mass is never fitted.

The limiting operation is important: form the finite-mass ensemble average first,
then take \(m\to0\).  In particular, the area observable retains a finite
fast-velocity (area-anomaly) contribution that would be missed by simply
substituting an overdamped equation into every expression.

## 2. Harmonic apparatus with fixed contact time

For finite mass the stated SDE is

\[
\begin{aligned}
dr&=v\,dt,\\
m\,dv&=(-Kr-\gamma v+BRv+f)\,dt+\sqrt{2\gamma T}\,dW,\\
df&=-\frac{1}{\tau}f\,dt-\frac{\zeta}{\tau}v\,dt
       +\frac{\sqrt{2\zeta T_b}}{\tau}\,dZ.
\end{aligned}
\]

Here \(W\) and \(Z\) are independent two-dimensional Wiener processes.  The
contact force is a retained state; it is not reset during an experiment.

For fixed \(\tau\), define the mobility

\[
M=(\gamma I-BR)^{-1}
  =\frac{1}{\gamma^2+B^2}
    \begin{pmatrix}\gamma&B\\-B&\gamma\end{pmatrix}.
\]

After the finite-mass average and the small-mass limit, the slow state is
\(q=(r,f)\), with linear SDE

\[
dq=Aq\,dt+G_W\,dW+G_Z\,dZ,
\]

where

\[
A=\begin{pmatrix}
-MK&M\\
\frac{\zeta}{\tau}MK&-\frac{I}{\tau}-\frac{\zeta}{\tau}M
\end{pmatrix},
\quad
G_W=\sqrt{2\gamma T}\begin{pmatrix}M\\-\frac{\zeta}{\tau}M\end{pmatrix},
\quad
G_Z=\begin{pmatrix}0\\\frac{\sqrt{2\zeta T_b}}{\tau}I\end{pmatrix}.
\]

Consequently \(Q=G_WG_W^T+G_ZG_Z^T\).  Let \(P=(I\ \ 0)\) select the
position components.  The prepared covariance is

\[
C_0=\begin{pmatrix}C_r&0\\0&\frac{\zeta T_b}{\tau}I\end{pmatrix},
\qquad
C_r=\texttt{initial\_covariance}.
\]

The velocity and contact force are initially independent of position and of
each other.  The stationary covariance \(C_\infty\) solves

\[
AC_\infty+C_\infty A^T+Q=0,
\]

and the covariance at observation time \(t\) is

\[
C(t)=C_\infty+e^{At}(C_0-C_\infty)e^{A^Tt},
\qquad
\Sigma_r(t)=PC(t)P^T.
\]

Therefore

\[
\mathbb E[x^2]=\Sigma_{r,11},\quad
\mathbb E[xy]=\Sigma_{r,12},\quad
\mathbb E[y^2]=\Sigma_{r,22}.
\]

### Fixed-time area

The deterministic overdamped velocity is \(Hq\), where

\[
H=(-MK\ \ M),
\qquad
W_A=\operatorname{sym}(P^TRH),
\qquad
\operatorname{sym}(X)=\tfrac12(X+X^T).
\]

Let \(X_A\) be the solution of

\[
A^TX_A+X_AA=-W_A.
\]

The finite-mass-to-zero area prediction is

\[
\boxed{
\mathbb E\!\left[\int_0^t r^TRv\,ds\right]
=t\left(\operatorname{tr}(W_AC_\infty)+T\operatorname{tr}(RM)\right)
 +\operatorname{tr}\!\left[X_A\bigl(C_0-C(t)\bigr)\right].
}
\]

The term \(T\operatorname{tr}(RM)=-2TB/(\gamma^2+B^2)\) is the fast fluid
velocity area anomaly.  It comes from taking the finite-mass area before the
limit; it is not an extra force or a measurement correction.

## 3. Inertial-scale contact preparation

If `memory_mass_ratio` is present, set \(\tau=m\rho\), with
\(\rho=\texttt{memory\_mass\_ratio}\), at every positive mass.  Both the
velocity and contact force then belong to the fast layer.  On the slow position
scale the effective mobility and white-force covariance are

\[
\bar M=((\gamma+\zeta)I-BR)^{-1},
\qquad
\bar Q=2(\gamma T+\zeta T_b)\bar M\bar M^T,
\qquad
\bar A=-\bar M K.
\]

Thus the slow position covariance is obtained from

\[
\bar A\bar S+\bar S\bar A^T+\bar Q=0,
\quad
\Sigma_r(t)=\bar S+e^{\bar A t}(C_r-\bar S)e^{\bar A^Tt}.
\]

The independently prepared \(v\) and \(f\) covariances live only in the
vanishing initial fast layer for the position readouts.  They do, however,
determine the stationary fast covariance used for the area anomaly.

Use the scaled fast variables

\[
u=\sqrt m\,v,\qquad h=\sqrt{m\rho}\,f,
\]

and fast time \(s=t/m\).  Their stationary Ornstein--Uhlenbeck matrix and
noise covariance are

\[
A_f=\begin{pmatrix}
-\gamma I+BR&I/\sqrt\rho\\
-\zeta I/\sqrt\rho&-I/\rho
\end{pmatrix},
\qquad
Q_f=\operatorname{diag}\left(2\gamma T I,\frac{2\zeta T_b}{\rho}I\right).
\]

Let \(S_f\) solve \(A_fS_f+S_fA_f^T+Q_f=0\), and define

\[
J_f=-S_fA_f^{-T}.
\]

The antisymmetric fast contribution is

\[
a_f=(J_f)_{12}-(J_f)_{21}.
\]

For \(\zeta=0\), this reduces to \(T\operatorname{tr}(RM)\).  For the
inertial-scale preparation, replace \(A,C_\infty,C_0,W_A\) in the area formula
by \(\bar A,\bar S,C_r,\operatorname{sym}(R\bar A)\), respectively, and replace
the anomaly term by \(a_f\):

\[
\mathbb E[\text{area}]
=t\left(\operatorname{tr}(\operatorname{sym}(R\bar A)\bar S)+a_f\right)
 +\operatorname{tr}\!\left[\bar X_A(C_r-\Sigma_r(t))\right],
\]

where \(\bar A^T\bar X_A+\bar X_A\bar A=-\operatorname{sym}(R\bar A)\).

## 4. Calibration and fitted friction

The calibration contains 96 records.  Every record has \(B=0\) and
\(\zeta=0\); there are two temperatures, two stiffness pairs, two initial
covariances, six times, and all four readouts.  The uncertainty is the same
independent \(\sigma=0.0006\) for every record.

At zero field and zero memory, the formulas simplify to

\[
\begin{aligned}
\Sigma_{xx}(t)&=\frac{T}{k_x}+\left(C_{xx}-\frac{T}{k_x}\right)e^{-2k_xt/\gamma},\\
\Sigma_{xy}(t)&=C_{xy}e^{-(k_x+k_y)t/\gamma},\\
\Sigma_{yy}(t)&=\frac{T}{k_y}+\left(C_{yy}-\frac{T}{k_y}\right)e^{-2k_yt/\gamma},\\
A(t)&=\frac{k_x-k_y}{k_x+k_y}C_{xy}
      \left(1-e^{-(k_x+k_y)t/\gamma}\right).
\end{aligned}
\]

The common friction is determined by the bounded weighted least-squares
objective

\[
\chi^2(\gamma)=\sum_i
\left(\frac{\widehat y_i(\gamma)-y_i}{\sigma_i}\right)^2,
\qquad 0.5\leq\gamma\leq1.5.
\]

Evaluating this objective on the supplied data gives the cross-check
\(\gamma\simeq0.80043\) (reduced \(\chi^2\simeq0.866\)); the data do not
introduce any second fitted parameter.

## 5. Periodic magnetic channel: stationary small-mass reduction

For `geometry="periodic_channel"`, remove the harmonic trap and use

\[
b(x)=B_0+B_1\cos(x+\phi),\quad b'(x)=-B_1\sin(x+\phi),
\]

\[
U(x)=V\cos x,\quad F_x(x)=-U'(x)=V\sin x,
\quad F_y(x)=F_\perp\cos(x+\phi_\perp).
\]

The force vector is \(F(x)=(F_x,F_y)^T\).  The contact time is always
\(\tau=m\rho\) in this geometry.  The field is evaluated at the current
position and has no work contribution.

The fast variables at a fixed \(x\) are again \((u,h)\).  For one fluid
state, define

\[
\mathcal A(b)=\begin{pmatrix}
-\gamma I+bR&I/\sqrt\rho\\
-\zeta I/\sqrt\rho&-I/\rho
\end{pmatrix},
\quad
\mathcal Q=\operatorname{diag}\left(2\gamma T\Theta,\frac{2\zeta T_b}{\rho}I\right),
\]

where \(\Theta=I\) for an isotropic fluid.  For directional reservoirs,

\[
\Theta=(1+\alpha)n_1n_1^T+(1-\alpha)n_2n_2^T,
\]

\[
n_1=(\cos\psi,\sin\psi)^T,\qquad
n_2=(-\sin\psi,\cos\psi)^T,
\]

with \(\alpha=\texttt{fluid\_anisotropy}\) and
\(\psi=\texttt{fluid\_axis}\).  This preserves total drag \(-\gamma v\),
while changing the two independent noise strengths.

Let \(E_u=(I\ \ 0)^T\) select the first two (velocity) coordinates of a
four-vector, and let \(e_{u_x}\) select its first coordinate.

For the no-valve case, let \(S\) solve

\[
\mathcal AS+S\mathcal A^T+\mathcal Q=0,
\]

and use the local response/cross-covariance matrices

\[
\mathcal C=\begin{pmatrix}M_b&\sqrt{\zeta\rho}\,M_b\end{pmatrix},
\qquad M_b=((\gamma+\zeta)I-bR)^{-1},
\]

\[
K=\mathcal C S E_u,\qquad D=\operatorname{sym}(K),
\qquad c_b=(\partial_b\mathcal C)S e_{u_x},
\]

where the first two fast coordinates are the velocity coordinates.  In the
isotropic case, \(D=((\gamma T+\zeta T_b)/((\gamma+\zeta)^2+b^2))I\).
Directional reservoirs generally make \(D\) anisotropic.

### Valve conditioning

With a valve, state \(s\in\{-1,+1\}\) has

\[
\gamma_s=\gamma(1+s\,\delta_\gamma),\qquad
T_s=T(1+s\,\delta_T),
\]

and switches at physical rate \(\texttt{valve\_rate}/m\).  On fast time the
switching rate is therefore \(\lambda=\texttt{valve\_rate}\).  In each state
use \(\mathcal A_s,\mathcal Q_s\) obtained by replacing \(\gamma,T\) by
\(\gamma_s,T_s\), including \(2\gamma_sT_s\Theta\) in the fluid block.

Let \(S_s=\mathbb E[(u,h)(u,h)^T\,\mathbf 1_{\{s\}}]\) be the
state-weighted second moments (so each has total weight one half).  They solve
the coupled Lyapunov equations

\[
\mathcal A_sS_s+S_s\mathcal A_s^T+\tfrac12\mathcal Q_s
 +\lambda(S_{-s}-S_s)=0.
\]

The symmetric valve has state weights one half.  Define the 2-by-4
response matrices \(\mathcal C_s\) by

\[
\mathcal C_s\mathcal A_s+\lambda(\mathcal C_{-s}-\mathcal C_s)=-P_f,
\qquad P_f=(I\ \ 0),
\]

and their field derivatives \(\mathcal D_s=\partial_b\mathcal C_s\), obtained
by differentiating this linear system.  Then use

\[
M=\tfrac12\sum_s\mathcal C_sE_u,\quad
K=\sum_s\mathcal C_sS_sE_u,\quad
D=\operatorname{sym}(K),\quad
c_b=\sum_s\mathcal D_sS_se_{u_x}.
\]

The valve clock preserves position, velocity, and retained force at switches;
there is no impulse or state reset.  The same fluid Wiener process continuing
across switches is represented by the conditional diffusion and switching
equations above.

### Effective periodic generator

After the prescribed finite-mass stationary average and the small-mass limit,
the effective longitudinal coefficients are

\[
\mu(x)=M(x)F(x)+b'(x)c_b(x),
\qquad
d_x(x)=D_{xx}(x).
\]

The normalized periodic density \(p(x)\) solves the forward equation

\[
0=\mathcal Lp=-\partial_x(\mu_xp)+\partial_x^2(d_xp),
\qquad
\int_0^{2\pi}p(x)\,dx=1.
\]

All velocity, contact-force, valve, and transverse-position variables have been
averaged out.  A density prediction for harmonic \(n\) is

\[
\langle\cos(nx)\rangle=\int p(x)\cos(nx)\,dx,
\qquad
\langle\sin(nx)\rangle=\int p(x)\sin(nx)\,dx.
\]

## 6. Weighted transverse circulation cumulants

Let

\[
a(x)=\begin{cases}\cos(nx),&\texttt{quadrature=cos},\\
\sin(nx),&\texttt{quadrature=sin},\end{cases}
\qquad
Y(t)=\int_0^t a(x(s))v_y(s)\,ds.
\]

The local homogenized coefficients needed by the supplied circulation
approximation are

\[
g(x)=a(x)\mu_y(x)+a'(x)K_{yx}(x),
\qquad
h(x)=a(x)^2D_{yy}(x).
\]

The \(a'K_{yx}\) term is the cross-covariance correction from eliminating the
fast variables.  For higher cumulants, the documented approximation treats the
effective longitudinal Brownian increment and detector Brownian increment as
independent; hence only \(d_x\) enters the \(x\)-generator and only \(h\) enters
the detector-noise term.  No detector noise, reset, or background subtraction
is added.

Introduce the tilted operator

\[
\mathcal L_k=\mathcal L+k\,g(x)+k^2h(x),
\]

and let \(\lambda(k)\) be its principal eigenvalue.  Stationary long-time
cumulant rates are

\[
\lim_{t\to\infty}\frac{\mathbb E[Y]}t=\lambda'(0),\quad
\lim_{t\to\infty}\frac{\operatorname{Var}Y}t=\lambda''(0),\quad
\lim_{t\to\infty}\frac{\mathbb E[(Y-\mathbb EY)^3]}t=\lambda'''(0).
\]

Equivalently, these derivatives can be evaluated by perturbing the stationary
forward problem with Poisson equations and fixing each correction to have zero
mass.  If \(p\) is the normalized stationary density, the first rate is

\[
c_1=\int g p.
\]

The second and third rates follow from the first and second zero-mass response
densities under \(\mathcal L_k\); this is exactly the cumulant expansion of the
tilted generator above.  The area/circulation order of limits is: stationary
finite-mass ensemble, then \(t\to\infty\) for these rates, then \(m\to0\).

## 7. Defaults and scope assumptions

For harmonic inputs, omitted values are independently filled as
\(\zeta=0\), \(\tau=1\), and \(T_b=T\).  Inputs with no geometry are harmonic;
channel inputs do not use time, stiffness, initial covariance, or harmonic
readout fields.  Channel defaults are valve rate one, zero valve contrasts,
zero transverse drive, and zero fluid anisotropy; the stated known parameter
ranges are assumed to keep all actual fluid temperatures positive.

The predictions use only the stated baths and contacts.  There is no fluid flow,
electric drive, extra collision process, spatial boundary, feedback, force reset,
sampling correction, or measurement noise.  The magnetic force does no work.
The calibration fit estimates only \(\gamma\), and prediction outputs are
returned in the input order, including an empty result for an empty experiment
list.
