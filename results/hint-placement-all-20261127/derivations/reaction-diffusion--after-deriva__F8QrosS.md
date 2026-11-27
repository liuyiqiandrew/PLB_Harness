# Governing equations and assumptions

## 1. Notation and local equilibrium

Let \(L=10^{-3}\,\mathrm m\), and write the free-species concentrations as

\[
  a=c_A,\qquad b=c_B,\qquad q=c_C,\qquad p=c_P.
\]

The measured fields are total constituent concentrations

\[
  A=a+p,\qquad B=b+p,\qquad C_{\rm total}=q+2p=A+B.
\]

The bulk model imposes local electroneutrality and instantaneous association
equilibrium:

\[
 q=a+b,
 \qquad
 p=K\,a b q^2,
 \qquad K=0.5\;(\mathrm{m^3/mol})^3.
\]

Thus, given a physically admissible total state \((A,B)\), \(p\) is the root

\[
 p=K(A-p)(B-p)(A+B-2p)^2,
 \qquad 0\leq p\leq\min(A,B),
\]

and

\[
 a=A-p,\qquad b=B-p,\qquad q=A+B-2p.
\]

This algebraic closure is the \(k_{\rm off}\to\infty\) limit of the finite-rate
reaction. Reaction does not appear as a source in the total equations because
the forward stoichiometric change \((-1,-1,-2,+1)\) preserves both \(A\) and
\(B\), as well as charge.

The initial profiles supplied to predict are total concentrations. They are
known linearly between mesh points and must be interpreted as such; they are
not free-ion profiles.

## 2. Deterministic transport

Use the dimensionless electric potential

\[
 \psi=\frac{F\phi}{RT},
\]

and diffusion coefficients

\[
 D_A=D,\qquad D_B=4D,\qquad D_C=2D,\qquad D_P=0.15D.
\]

The Nernst--Planck/Fick fluxes are

\[
 J_i=-D_i\left(\partial_x c_i+z_i c_i\partial_x\psi\right),
 \quad (z_A,z_B,z_C,z_P)=(1,1,-1,0),
\]

or explicitly

\[
 \begin{aligned}
 J_A&=-D_A(a_x+a\psi_x),\\
 J_B&=-D_B(b_x+b\psi_x),\\
 J_C&=-D_C(q_x-q\psi_x),\\
 J_P&=-D_Pp_x.
 \end{aligned}
\]

The self-consistent field has zero electric current in the electroneutral bulk:

\[
 J_A+J_B-J_C=0.
\]

Consequently,

\[
 \boxed{
 \psi_x=-\frac{D_Aa_x+D_Bb_x-D_Cq_x}
 {D_Aa+D_Bb+D_Cq}}
\]

at every position and time. Substitution gives the free-ion fluxes without
introducing an independent electric-field unknown.

Total constituent conservation is therefore

\[
 \boxed{
 \begin{aligned}
 A_t&=-\partial_x(J_A+J_P),\\
 B_t&=-\partial_x(J_B+J_P),
 \end{aligned}}
\]

with the species concentrations reconstructed algebraically from \((A,B)\).
Both ends block every species:

\[
 J_A=J_B=J_C=J_P=0\quad\text{at }x=0,L.
\]

The reaction is assumed isothermal: its binding energy is exchanged with the
thermostat and does not modify \(D\), \(T\), or the flux laws.

## 3. Calibration reduction and fit for \(D\)

Every calibration preparation contains only one cation constituent, so \(p=0\).
For an A-only preparation, \(q=a=A\), and the zero-current condition gives

\[
 \psi_x=-\frac{D_A-D_C}{D_A+D_C}\frac{A_x}{A}.
\]

The A flux consequently reduces to

\[
 J_A=-\frac{2D_AD_C}{D_A+D_C}A_x
     =-\frac{4D}{3}A_x.
\]

Thus

\[
 A_t=\frac{4D}{3}A_{xx}
 \quad\text{(A-only)}.
\]

Similarly, for a B-only preparation, \(q=b=B\), giving

\[
 J_B=-\frac{2D_BD_C}{D_B+D_C}B_x
     =-\frac{8D}{3}B_x,
 \qquad
 B_t=\frac{8D}{3}B_{xx}.
\]

Both cases have reflecting Neumann boundary conditions. If \(f(x)\) is the
known initial total profile, the corresponding prediction is the cosine
diffusion solution

\[
 y(x,t)=\bar f+
 \sum_{n=1}^{\infty} f_n
 \exp\!\left[-D_{\rm eff}\left(\frac{n\pi}{L}\right)^2t\right]
 \cos\!\left(\frac{n\pi x}{L}\right),
\]

where \(D_{\rm eff}=4D/3\) for A-only and \(8D/3\) for B-only, and

\[
 \bar f=\frac1L\int_0^L f(x)\,dx,\qquad
 f_n=\frac2L\int_0^L f(x)
 \cos\!\left(\frac{n\pi x}{L}\right)dx.
\]

The fitted parameter is the single positive \(D\) minimizing the independent
Gaussian weighted residual objective

\[
 \chi^2(D)=
 \sum_{r,t,x,i\in\{A,B\}}
 \left[
 \frac{y_{r,i}(x,t;D)-y^{\rm obs}_{r,i}(x,t)}{\sigma_{r,i}(x,t)}
 \right]^2,
 \qquad D>0.
\]

The calibration records use total concentrations in both the initial field and
the observations. The fitted \(D\) is then also used for mixed preparations and
for fluctuation correlations.

## 4. Mixed-preparation prediction

For a mixed initial profile, the prediction is the coupled nonlinear initial
value problem in Sections 1--2. At each state evaluation:

1. solve the scalar association equation for \(p\) at each spatial point;
2. form \(a,b,q\) and their spatial gradients;
3. eliminate \(\psi_x\) with the zero-current formula;
4. form \(J_A+J_P\) and \(J_B+J_P\);
5. apply total conservation with zero total flux at both ends.

No reaction-rate parameter is fitted or retained in this limit. No imposed
electric, chemical, or fluid flow is present.

## 5. Uniform equilibrium fluctuations

For prescribed positive means \(\bar T=(\bar A,\bar B)\), obtain the uniform
equilibrium species vector

\[
 \bar c=(\bar a,\bar b,\bar q,\bar p)^T
\]

from the same closure. Define the charge and constituent maps

\[
 z=(1,1,-1,0)^T,
 \qquad
 R=\begin{pmatrix}1&0&0&1\\0&1&0&1\end{pmatrix}.
\]

The ideal species covariance after imposing instantaneous bulk
electroneutrality is the charge-conditioned matrix

\[
 C_s=\operatorname{diag}(\bar c)
 -\frac{(\operatorname{diag}(\bar c)z)
 (\operatorname{diag}(\bar c)z)^T}
 {z^T\operatorname{diag}(\bar c)z}.
\]

Its two constituent coordinates give the local chemical susceptibility

\[
 C=R C_s R^T.
\]

Equivalently, if \(\delta T=(\delta A,\delta B)^T\), the fast chemistry and
charge constraints give the linear relation

\[
 \delta c=C_sR^TC^{-1}\delta T.
\]

For transport, define the diagonal species mobility matrix

\[
 \Lambda=\operatorname{diag}
 (D\bar a,\,4D\bar b,\,2D\bar q,\,0.15D\bar p).
\]

Eliminating the fluctuating electric field by requiring zero instantaneous
charge current projects this mobility to

\[
 \Lambda_0=\Lambda-
 \frac{(\Lambda z)(\Lambda z)^T}{z^T\Lambda z}.
\]

The constituent mobility is

\[
 M=R\Lambda_0R^T.
\]

For the reflecting cell, the nonzero spatial modes are cosines. For harmonic
integer \(h\geq1\),

\[
 k_h=\frac{h\pi}{L},
 \qquad
 \frac{d}{dt}u_h(t)=-k_h^2 M C^{-1}u_h(t)
 \quad\text{(deterministic relaxation)}.
\]

The reaction and charge relaxation times are taken negligible compared with
this mode relaxation, so no \(k_{\rm off}\) or charge-relaxation rate appears.

The task stipulates independent ideal total-constituent fluctuations at equal
time. Thus, for every nonzero mode,

\[
 \Sigma_0=\operatorname{diag}(\bar A,\bar B).
\]

Indeed, with the stated definition of \(u_h\), the local ideal covariance
\(\bar T_i\delta_{ij}\delta(x-x')/(N_AA_{\rm cs})\) gives

\[
 2N_AA_{\rm cs}L\,\mathbb E[u_h(0)u_h(0)^T]=\Sigma_0,
\]

because \(L^{-2}\int_0^L\cos^2(k_hx)\,dx=1/(2L)\). The zero mode is absent
because the two global constituent amounts are fixed.

Therefore the reported lag covariance is

\[
 \boxed{
 S_h(t)=
 \exp\!\left[-k_h^2\,M C^{-1}t\right]
 \operatorname{diag}(\bar A,\bar B)}.
\]

The matrix is ordered A, B in both indices. At \(t=0\), it is the stipulated
diagonal equal-time covariance; for positive lag, the left matrix exponential
propagates the first index. The only fitted quantity entering this expression
is the same positive diffusivity \(D\) obtained from calibration.

