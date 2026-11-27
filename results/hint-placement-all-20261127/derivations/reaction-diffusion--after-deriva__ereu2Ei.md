# Governing derivation

## 1. State variables and assumptions

Let \(L=10^{-3}\,\mathrm{m}\), and write the free-species concentrations as

\[
  a=c_A,\qquad b=c_B,\qquad c=c_C,\qquad p=c_P.
\]

The diffusion coefficients are

\[
  (D_A,D_B,D_C,D_P)=D(1,4,2,0.15),
\]

and the valences are \(z=(1,1,-1,0)\). The dimensionless electric potential is

\[
  \psi=F\Phi/(RT).
\]

The model assumes an ideal, dilute, isothermal, quiescent one-dimensional bulk. There is no imposed voltage, current, flow, or external stochastic forcing. Debye-scale charge structure and charge-relaxation transients are removed by imposing bulk electroneutrality and zero total electric current. Reaction heat is taken up by the thermostat, so it does not modify any diffusion coefficient.

The measured conserved variables are total constituents

\[
  A=a+p,\qquad B=b+p,
\]

with total C equal to \(A+B\). Local fast association gives

\[
  p=Kabc^2,\qquad K=0.5\,(\mathrm{m^3/mol})^3,
\]

and electroneutrality gives \(c=a+b\). Therefore, at every point the free/bound state is obtained from the unique physical root

\[
  p=K(A-p)(B-p)(A+B-2p)^2,
  \qquad 0\leq p\leq\min(A,B),
\]

followed by

\[
  a=A-p,\qquad b=B-p,\qquad c=A+B-2p.
\]

This local algebraic solve is the \(k_{\rm off}\to\infty\) limit. It is applied to the initial state as well as to every later state.

## 2. Mean transport equations

For finite \(k_{\rm off}\), define the net association production rate of \(P\) by

\[
  r=k_{\rm off}(Kabc^2-p).
\]

The species balances are

\[
  \partial_t
  \begin{pmatrix}a\\b\\c\\p\end{pmatrix}
  =-\partial_x
  \begin{pmatrix}J_a\\J_b\\J_c\\J_p\end{pmatrix}
  +r\begin{pmatrix}-1\\-1\\-2\\1\end{pmatrix}.
\]

The Nernst--Planck/Fick fluxes are

\[
\begin{aligned}
  J_a&=-D_A(a_x+a\psi_x),\\
  J_b&=-D_B(b_x+b\psi_x),\\
  J_c&=-D_C(c_x-c\psi_x),\\
  J_p&=-D_P p_x.
\end{aligned}
\]

The association stoichiometry conserves both measured constituents and charge. Thus, after taking the fast-reaction limit, the reduced conservation laws are

\[
  \partial_t A=-\partial_x(J_a+J_p),
  \qquad
  \partial_t B=-\partial_x(J_b+J_p),
\]

where \(a,b,c,p\) are the local equilibrium functions of \(A,B\) above.

The electric field is determined instantaneously from

\[
  0=J_a+J_b-J_c.
\]

Solving this equation gives

\[
  \psi_x=\frac{-D_Aa_x-D_Bb_x+D_Cc_x}
                 {D_Aa+D_Bb+D_Cc}.
\]

Using \(c_x=a_x+b_x\), this can also be written

\[
  \psi_x=\frac{a_x-2b_x}{a+4b+2c}.
\]

The blocking boundaries impose zero flux for the reduced constituent transport,

\[
  (J_a+J_p)|_{x=0,L}=0,\qquad
  (J_b+J_p)|_{x=0,L}=0,
\]

with the underlying physical statement that every species is blocked. The zero-current condition is imposed throughout the bulk, including at the boundary in the limiting reduced description.

## 3. What the calibration identifies

Every calibration preparation contains only one cation constituent. If \(B=0\), then \(p=b=0\) and \(a=c=A\). If \(A=0\), then \(p=a=0\) and \(b=c=B\). For a cation with diffusivity \(D_+\) paired with an anion of diffusivity \(2D\), zero current reduces the cation/anion pair to the ambipolar equation

\[
  \partial_t q=D_{\rm amb}\,q_{xx},
  \qquad
  D_{\rm amb}=\frac{2D_+\,(2D)}{D_++2D}.
\]

Consequently,

\[
  D_{\rm amb,A}=\frac43D,
  \qquad
  D_{\rm amb,B}=\frac83D.
\]

Blocked ends give Neumann modes. In the continuum, for \(q(x,0)=q_0(x)\),

\[
  q(x,t)=\bar q+
  \sum_{n\geq1}q_n\exp[-D_{\rm amb}(n\pi/L)^2t]
  \cos(n\pi x/L).
\]

For the supplied 65-point equally spaced mesh, the corresponding Neumann discrete eigenvalue is

\[
  \lambda_n=\frac{4}{\Delta x^2}
  \sin^2\!\left(\frac{n\pi}{2(N-1)}\right),
  \qquad n=0,\ldots,N-1.
\]

The calibration fit is the one-parameter positive weighted least-squares problem

\[
  \widehat D=\arg\min_{D>0}
  \sum_{r,t,x,i}
  \left(\frac{\widehat y_{r,t,x,i}(D)-y_{r,t,x,i}}
  {\sigma_{r,t,x,i}}\right)^2.
\]

The supplied data have \(R=4\), \(T=51\), \(X=65\), \(t=0,5,\ldots,250\,\mathrm{s}\), and \(\sigma=0.003\,\mathrm{mol\,m^{-3}}\) throughout. Evaluating the single-cation mode solution gives

The supplied initial arrays are total constituent concentrations, with the stated values interpreted as linearly interpolated profiles between mesh points; they are not free-ion profiles. The measured concentration arrays likewise contain total A and total B only.

\[
  \widehat D\simeq1.00\times10^{-9}\,\mathrm{m^2/s}
\]

(the direct weighted fit is approximately \(1.0001\times10^{-9}\,\mathrm{m^2/s}\)).

## 4. Linear equilibrium fluctuations

For a uniform mixture with prescribed totals \((A,B)\), let

\[
  s=(a,b,c,p)^T,
  \quad
  q=(1,1,-1,0)^T,
  \quad
  Q=
  \begin{pmatrix}1&0&0&1\\0&1&0&1\end{pmatrix}.
\]

Here \(Qs=(A,B)^T\). Define

\[
  P=\operatorname{diag}(s),
  \qquad
  \Sigma=P-\frac{(Pq)(Pq)^T}{q^TPq}.
\]

\(\Sigma\) is the ideal species covariance after the fast local charge constraint. The corresponding two-constituent susceptibility used to convert a total-constituent perturbation into its equilibrated species perturbation is

\[
  \chi=Q\Sigma Q^T.
\]

The independent Brownian species flux noises have covariance

\[
  \langle\eta_i(x,t)\eta_j(x',t')\rangle
  =\frac{2D_i s_i}{N_AA_{\rm cs}}
   \delta_{ij}\delta(x-x')\delta(t-t').
\]

Let

\[
  M=\operatorname{diag}(D_i s_i).
\]

The fluctuating electric field removes the instantaneous charge-current component. The resulting projected mobility is

\[
  \widetilde M
  =M-\frac{(Mq)(Mq)^T}{q^TMq},
  \qquad
  \Lambda=Q\widetilde M Q^T.
\]

Association reaction events have stoichiometric vector

\[
  \nu=(-1,-1,-2,1)^T.
\]

At equilibrium, forward and reverse event rates are both \(k_{\rm off}p\), so their combined fast internal noise covariance is proportional to \(2k_{\rm off}p\,\nu\nu^T\). Since \(Q\nu=0\) and \(q^T\nu=0\), these events do not directly inject noise into either measured constituent or into the charge-current constraint; their role in the limit is to enforce the local equilibrium manifold.

For a nonzero Neumann cosine mode \(h\), set

\[
  k_h=\frac{h\pi}{L}.
\]

The linear deterministic relaxation matrix for the equilibrated total-constituent amplitudes is

\[
  R_h=k_h^2\Lambda\chi^{-1}.
\]

Thus the mode propagator is \(G_h(t)=\exp(-R_ht)\). The zero mode is omitted because both global constituent amounts are fixed.

## 5. Detector covariance and requested correlation

The task specifies independent ideal total-constituent number fluctuations at equal time. In the \(A,B\) order, use

\[
  C_0=\operatorname{diag}(A,B).
\]

The corresponding local white-noise normalization is

\[
  \mathbb E[\delta y_i(x)\delta y_j(x')]
  =\frac{(C_0)_{ij}}{N_AA_{\rm cs}}\delta(x-x'),
\]

and for \(h\geq1\), cosine orthogonality gives

\[
  \mathbb E[u_h(0)u_h(0)^T]
  =\frac{C_0}{2N_AA_{\rm cs}L}.
\]

Therefore the requested normalization cancels the area, particle-number, and mode-volume factors. The correlation matrix to return is

\[
  S_h(t)=2N_AA_{\rm cs}L\,\mathbb E[u_h(t)u_h(0)^T]
  =\exp(-R_ht)\,C_0.
\]

In particular, \(S_h(0)=\operatorname{diag}(A,B)\), \(S_h(t)\) is generally not symmetric at positive lag, and the same fitted \(D\) used by the mean-profile model is used in \(M\), \(\Lambda\), and \(R_h\). No additional fit parameter or detector-noise term is present.
