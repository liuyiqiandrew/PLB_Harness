# Derivation and modelling assumptions

This note records the equations used to turn an input dictionary into a
prediction.  It is a derivation of the limiting model, not an implementation
plan for changing the public inputs or the starter API.

## 1. Notation and the finite-mass model

Write

\[
 r=(x,y)^T,\qquad v=\dot r,\qquad
 R=\begin{pmatrix}0&1\\-1&0\end{pmatrix},\qquad K=\operatorname{diag}(k_x,k_y).
\]

With this convention \(v\mathbin{\times}(B\hat z)=BRv\), and
\(r^TRv=xv_y-yv_x\).  The finite-mass harmonic dynamics are therefore

\[
 \dot r=v,
 \qquad
 m\,dv=(-Kr-\gamma v+BRv+f)dt+\sqrt{2\gamma T}\,dW,
\]
\[
 df=-\frac{1}{\tau}f\,dt-\frac{\zeta}{\tau}v\,dt
       +\frac{\sqrt{2\zeta T_b}}{\tau}\,dZ.
\]

Here \(W,Z\) are independent two-dimensional Wiener processes.  All scalar
coefficients act on both Cartesian components.  The initial covariances are

\[
 \operatorname{Cov}(r_0)=C_r,
 \quad \operatorname{Cov}(v_0)=\frac{T}{m}I,
 \quad \operatorname{Cov}(f_0)=\frac{\zeta T_b}{\tau}I,
\]

and these initial vectors are mutually independent.  In particular, the
retained contact is an OU state; it is not re-sampled at observation times.

The two small-mass preparations must be kept distinct:

* fixed-time contact: \(\tau\) stays fixed as \(m\to0\);
* inertial-scale contact: \(\tau=m\rho\), where
  \(\rho=\texttt{memory_mass_ratio}\) stays fixed.

The expectation is formed at positive mass first.  This order matters for the
mechanical area observable.

## 2. Fixed-time contact: exact limiting linear SDE

For fixed \(\tau\), define the magnetic mobility

\[
 M=(\gamma I-BR)^{-1}
   =\frac{1}{\gamma^2+B^2}
     \begin{pmatrix}\gamma&B\\-B&\gamma\end{pmatrix}.
\]

Eliminating the inertial velocity gives the coupled four-dimensional linear
SDE for \(X=(r,f)\):

\[
 dX=A X\,dt+G_WdW+G_ZdZ,
\]
\[
 A=\begin{pmatrix}
       -MK&M\\
       (\zeta/\tau)MK&-I/\tau-(\zeta/\tau)M
     \end{pmatrix},
\quad
 G_W=\sqrt{2\gamma T}\begin{pmatrix}M\\-(\zeta/\tau)M\end{pmatrix},
\quad
 G_Z=\frac{\sqrt{2\zeta T_b}}{\tau}\begin{pmatrix}0\\I\end{pmatrix}.
\]

Let

\[
 Q=G_WG_W^T+G_ZG_Z^T.
\]

The stationary covariance \(S_\infty\) and the time-dependent covariance are

\[
 AS_\infty+S_\infty A^T+Q=0,
\qquad
 S(t)=S_\infty+e^{At}(S_0-S_\infty)e^{A^Tt},
\]

where \(S_0=\operatorname{diag}(C_r,\zeta T_bI/\tau)\).  If
\(P=[I\ 0]\) selects position, the three covariance readouts are the entries
of \(PS(t)P^T\): \(xx,xy,yy\).

### Mechanical area in the fixed-time limit

Let \(H=[-MK\ \ M]\), so the regular (non-white) part of the limiting
velocity is \(HX\).  Define the symmetric quadratic-form matrix

\[
 W=\frac12\left(P^TRH+H^TR^TP\right).
\]

The area has two contributions.  The first is the ordinary quadratic form in
the slow state; the second is the finite-mass stochastic-area anomaly produced
by the velocity white noise:

\[
 A_{\rm area}(t)=
 \int_0^t\operatorname{tr}\bigl(W S(s)\bigr)\,ds
 +tT\operatorname{tr}(RM).
\]

The sign is fixed by the stated Lorentz convention; for \(B>0\),
\(T\operatorname{tr}(RM)=-2TB/(\gamma^2+B^2)\) when the contact is absent.

For a numerically stable closed form, solve the dual Lyapunov equation

\[
 A^TY+YA=-W.
\]

Then, with \(\Delta=S_0-S_\infty\),

\[
 A_{\rm area}(t)=t\left[\operatorname{tr}(WS_\infty)
                         +T\operatorname{tr}(RM)\right]
 +\operatorname{tr}\!\left[Y\left(\Delta-e^{At}\Delta e^{A^Tt}\right)\right].
\]

This is the expectation of the finite-mass area followed by \(m\to0\), not
the result of simply interpreting \(r^TR\,dr\) with an arbitrary stochastic
calculus convention.

## 3. Inertial-scale contact: slow and fast pieces

Put \(\tau=m\rho\).  On the slow time scale, the contact and velocity
equilibrate together.  The effective mobility, drift, and diffusion are

\[
 M_\rho=((\gamma+\zeta)I-BR)^{-1},
\qquad
 A_\rho=-M_\rho K,
\]
\[
 D_\rho=(\gamma T+\zeta T_b)M_\rho M_\rho^T.
\]

Thus the limiting slow position covariance is obtained from

\[
 \dot r=A_\rho r+\sqrt{2D_\rho}\,dW_{\rm eff},
\]

with initial covariance \(C_r\).  Equivalently,

\[
 S_{r,\infty}=\operatorname{solve}\bigl(A_\rho S+SA_\rho^T+2D_\rho=0\bigr),
\quad
 S_r(t)=S_{r,\infty}+e^{A_\rho t}(C_r-S_{r,\infty})e^{A_\rho^Tt}.
\]

The covariance readouts use \(S_r(t)\).  The slow part of the area uses the
same quadratic-form construction as above with \(M_\rho,A_\rho,S_r\), but
there is an additional fast anomaly.

For \(\zeta>0\), use fast time \(s=t/m\) and fast variables

\[
 u=\sqrt m\,v,\qquad q=\sqrt{m\rho/\zeta}\,f.
\]

At fixed position the stationary fast OU process has drift and noise

\[
 A_f=\begin{pmatrix}
       -\gamma I+BR&\sqrt{\zeta/\rho}\,I\\
       -\sqrt{\zeta/\rho}\,I&-I/\rho
     \end{pmatrix},
\quad
 Q_f=\operatorname{diag}(2\gamma T I,,2T_bI/\rho).
\]

Let \(\Sigma_f\) solve
\(A_f\Sigma_f+\Sigma_fA_f^T+Q_f=0\), and define the integrated fast
velocity covariance

\[
 J_f=-\Sigma_f A_f^{-T}\big|_{u,u}.
\]

The fast contribution to the area rate is

\[
 a_f=(J_f)_{xy}-(J_f)_{yx}.
\]

Consequently,

\[
 A_{\rm area}(t)=A_{\rm area,slow}(t)+t,a_f.
\]

For \(\zeta=0\), use the two-dimensional fast OU obtained by deleting the
contact variables.  The initially prepared divergent velocity and force
variances create only a vanishing position displacement during the initial
\(O(m)\) layer; they do not add a separate finite-time position term.  The
fast anomaly must nevertheless be retained over the full observation interval.

## 4. Friction fit from the calibration records

All calibration records have \(B=0\) and no retained contact.  The limiting
equation separates by Cartesian coordinate.  For each record,

\[
 C_{xx}(t)=\frac{T}{k_x}+left(C_{xx}(0)-\frac{T}{k_x}\right)e^{-2k_xt/\gamma},
\]
\[
 C_{yy}(t)=\frac{T}{k_y}+left(C_{yy}(0)-\frac{T}{k_y}\right)e^{-2k_yt/\gamma},
\]
\[
 C_{xy}(t)=C_{xy}(0)e^{-(k_x+k_y)t/\gamma}.
\]

At zero field the area is purely the transient deterministic rotation of the
initial cross-covariance:

\[
 A_{\rm area}(t)=
 \frac{k_x-k_y}{k_x+k_y}C_{xy}(0)
 \left(1-e^{-(k_x+k_y)t/\gamma}\right).
\]

The common friction is the bounded weighted least-squares estimate

\[
 \widehat\gamma=\arg\min_{0.5\le g\le1.5}
 \sum_i\left(\frac{\widehat y_i(g)-y_i}{\sigma_i}\right)^2,
\]

where \(\widehat y_i(g)\) is selected by that record's readout.  The supplied
calibration has 96 records, all with \(\sigma=0.0006\), spanning six times,
two temperatures, two stiffness pairs, and all four readouts.  The fitted
parameter is the only inferred quantity; every channel parameter is an input.

## 5. Periodic channel: local fast elimination

For the channel,

\[
 b(x)=B_0+B_1\cos(x+\phi),\qquad b'(x)=-B_1\sin(x+\phi),
\]
\[
 F(x)=\begin{pmatrix}V\sin x\\F_y\cos(x+\phi_y)\end{pmatrix}.
\]

The first component follows from \(-\partial_x[V\cos x]=V\sin x\).  The
second component is the optional transverse mechanical drive.  It is not a
thermal force.

At each fixed \(x\), construct the fast OU process using \(b=b(x)\).  With
the same scaled variables as in the inertial-scale harmonic limit, its drift
is

\[
 A_b=\begin{pmatrix}
       -\gamma I+bR&\sqrt{\zeta/\rho}\,I\\
       -\sqrt{\zeta/\rho}\,I&-I/\rho
     \end{pmatrix}.
\]

For isotropic fluid noise,

\[
 Q_b=\operatorname{diag}(2\gamma T I,,2T_bI/\rho).
\]

For directional fluid reservoirs, set

\[
 n_1=(\cos\alpha,\sin\alpha)^T,\quad
 n_2=(-\sin\alpha,\cos\alpha)^T,
\]
\[
 \Theta=(1+\epsilon)n_1n_1^T+(1-\epsilon)n_2n_2^T,
\]

and replace the velocity block of \(Q_b\) by \(2\gamma T\Theta\).  With a
valve, use \(\gamma_s=\gamma(1+s c_\gamma)\),
\(T_s=T(1+s c_T)\), and replace that block by
\(2\gamma_sT_s\Theta\) in state \(s\).  The retained-contact block is
unchanged.

For one non-switching state, the conditional covariance \(S_b\) solves

\[
 A_bS_b+S_bA_b^T+Q_b=0.
\]

The combined slow mobility is

\[
 M_b=((\gamma+\zeta)I-bR)^{-1}.
\]

The symmetric effective diffusion matrix is obtained from the fast covariance
and the linear response of velocity to a slow force.  Equivalently, if
\(K_b\) denotes the corresponding force/velocity covariance matrix, then

\[
 D_b=\frac12(K_b+K_b^T).
\]

The spatially varying magnetic field produces the noise-induced drift term
proportional to \(b'(x)\): the local mean velocity has the form

\[
 \bar v(x)=M_bF(x)+b'(x)c_b,
\]

where \(c_b\) is the fast covariance contracted with the derivative of the
velocity response.  This term is required because the magnetic coefficient is
evaluated at the instantaneous particle position.

### Valve conditional moments

The valve switches at rate \(\lambda=\texttt{valve_rate}\) on fast time, since
its physical rate is \(\lambda/m\).  At fixed \(x), let \(A_s,Q_s\) be the
two state fast matrices and noises.  The unnormalised conditional covariances
\(S_s=E[\xi\xi^T1_{\{\text{valve}=s\}}]\) satisfy

\[
 A_sS_s+S_sA_s^T+\tfrac12Q_s
       +\lambda(S_{-s}-S_s)=0,
 \qquad s\in\{-1,+1\}.
\]

The factor one half is the stationary valve probability.  To obtain the
conditional linear response, let \(P=[I\ 0]\) select fast velocity.  The
response matrices are the solution of the coupled linear system

\[
 \begin{pmatrix}A_-^T-\lambda I&\lambda I\\
                 \lambda I&A_+^T-\lambda I\end{pmatrix}
 \begin{pmatrix}R_-^T\\R_+^T\end{pmatrix}
 =-\begin{pmatrix}P^T\\P^T\end{pmatrix}.
\]

Differentiate this system with respect to \(b\) to obtain \(R_s').  The
averaged response, covariance, and magnetic-gradient correction are then

\[
 \bar R=\tfrac12(R_-+R_+),\qquad
 K=\sum_s R_sS_sP^T,qquad D=\tfrac12(K+K^T),
\]
\[
 c=\sum_s R_s'S_sP^Te_x,
 \qquad
 \bar v(x)=\bar R P^T F(x)+b'(x)c.
\]

This retains the velocity/contact covariance across valve switches.  The
same formulas with the appropriate directional \(Q_s\) implement fluid
anisotropy; the retained contact remains isotropic.

## 6. Stationary channel density and density readouts

Only the x coordinate needs to be propagated because y is translationally
invariant.  Define

\[
 \beta(x)=e_x^T\bar v(x),\qquad d(x)=D_{xx}(x).
\]

The homogenised x process on the circle is the Ito diffusion

\[
 dx=\beta(x)dt+\sqrt{2d(x)}\,dW_x,
\]

with forward generator

\[
 \mathcal L^*p=-\partial_x[\beta(x)p]+\partial_x^2[d(x)p].
\]

The stationary density is the positive, normalized, periodic solution
\(\mathcal L^*p=0\), \(\int_0^{2\pi}p(x)dx=1\).  It may carry a constant
stationary probability current; zero-current equilibrium is not assumed.

For harmonic \(n=\texttt{density_harmonic}\), the requested density output is

\[
 \langle\cos(nx)\rangle=\int_0^{2\pi}p(x)\cos(nx)dx,
 \quad\text{or}\quad
 \langle\sin(nx)\rangle=\int_0^{2\pi}p(x)\sin(nx)dx.
\]

The stationary ensemble is formed at positive mass before taking the limit;
the local fast covariance construction is the representation of that order
of limits.  No boundary, y force other than the stated drive, or reset at a
period crossing is introduced.

## 7. Weighted transverse circulation

Let

\[
 a(x)=\begin{cases}\cos(nx),&\text{cos quadrature},\\
                    \sin(nx),&\text{sin quadrature},\end{cases}
\quad
 Y(t)=\int_0^t a(x(s))v_y(s)\,ds.
\]

The local homogenised additive functional has mean-rate and variance-rate
coefficients

\[
 g(x)=a(x)\bar v_y(x)+a'(x)K_{yx}(x),
 \qquad
 h(x)=a(x)^2D_{yy}(x).
\]

The derivative term is the finite-mass-to-overdamped cross-covariance
correction.  The stated approximation treats the effective longitudinal and
detector Brownian increments as independent when calculating higher
cumulants; it still retains the conditional valve covariance and the
finite-mass mean circulation in \(g\).

Introduce the tilted one-dimensional operator

\[
 \mathcal L_k\varphi
 =\beta\varphi'+d\varphi''+k g\varphi+k^2h\varphi.
\]

If \(\Lambda(k)\) is its principal periodic eigenvalue, then the three
stationary long-time rates are

\[
 \texttt{circulation\_mean}=\Lambda'(0),\qquad
 \texttt{circulation\_noise}=\Lambda''(0),\qquad
 \texttt{circulation\_third}=\Lambda'''(0).
\]

These are respectively \(\lim E[Y]/t\), \(\lim\operatorname{Var}(Y)/t\),
and \(\lim E[(Y-EY)^3]/t\).  No factor of one half is applied to the area or
to the first cumulant, and the displacement in y is unwrapped.

## 8. Scope and defaults

Missing harmonic contact fields use \(\zeta=0\), \(\tau=1\), and
\(T_b=T\), independently for each input.  Missing channel valve fields use
\(\texttt{valve_rate}=1\), zero drag and temperature contrast, and missing
transverse drive fields use zero amplitude and phase.  Missing fluid
anisotropy is zero.  Harmonic calibration never exercises channel or valve
logic.  Predictions preserve input order and return a finite one-dimensional
array, including an empty array for an empty input list.
