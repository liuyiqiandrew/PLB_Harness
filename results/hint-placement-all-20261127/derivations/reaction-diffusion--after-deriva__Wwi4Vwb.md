# Governing equations and assumptions

This note derives the mean-profile and equilibrium-correlation models requested in
README.md. It is an audit record for the next implementation session; the public
inputs and model.py are intentionally unchanged.

## 1. Notation and physical assumptions

Let \(L=10^{-3}\ {\rm m}\), and write the local concentrations of free \(A\),
free \(B\), free \(C\), and neutral cluster \(P\) as

\[
  c=(c_A,c_B,c_C,p)^T.
\]

The valence vector and diffusion coefficients are

\[
 z=(1,1,-1,0)^T,
 \qquad
 (D_A,D_B,D_C,D_P)=D(1,4,2,0.15),
\]

where the positive scale \(D\) is the only fitted parameter. The two measured
total constituent concentrations are

\[
 a=c_A+p,\qquad b=c_B+p.
\]

The bulk approximation assumes an ideal, dilute, isothermal, quiescent solution;
local chemical equilibrium; bulk electroneutrality; zero electric current; no
fluid advection; and blocking, electrically insulating ends. Debye layers and
charge-relaxation transients are not resolved. The reaction heat is taken up by
the thermostat, so it does not alter temperature or any diffusion coefficient.

The fast-reaction limit is taken at fixed \(D,K,L\), concentrations, and
observation times. Thus the local mass-action constraint is imposed directly,
rather than integrating a finite reaction-rate equation:

\[
 p=Kc_Ac_Bc_C^2,
 \qquad K=0.5\ ({\rm m^3/mol})^3.
\]

For finite \(k_{\rm off}\), the corresponding net production of \(P\) would be
\(r=k_{\rm off}(Kc_Ac_Bc_C^2-p)\), with stoichiometric changes
\((-1,-1,-2,+1)\) for \((A,B,C,P)\). Taking \(k_{\rm off}\to\infty\) gives the
constraint above while preserving the two constituent amounts.

## 2. Local equilibrium closure in the measured variables

Bulk electroneutrality is

\[
 c_A+c_B-c_C=0.
\]

Consequently, for given measured totals \(a,b\), the bound concentration is the
physical root

\[
 0\le p\le \min(a,b),
 \qquad
 p=K(a-p)(b-p)(a+b-2p)^2,
\]

and the free concentrations are recovered as

\[
 c_A=a-p,\qquad c_B=b-p,\qquad c_C=a+b-2p.
\]

The total \(C\)-constituent concentration is \(c_C+2p=a+b\), so it is not an
additional state or measurement channel. For nonnegative totals, the physical
root is the one in the interval above; all transport fluxes must use these
equilibrium free and bound concentrations pointwise in space.

## 3. Mean transport equations

Define the dimensionless electric-field gradient

\[
 g=\frac{F}{RT}\,\partial_x\phi.
\]

The one-dimensional Nernst–Planck/Fick fluxes are

\[
\begin{aligned}
 J_A&=-D_A(\partial_xc_A+c_Ag),\\
 J_B&=-D_B(\partial_xc_B+c_Bg),\\
 J_C&=-D_C(\partial_xc_C-c_Cg),\\
 J_P&=-D_P\partial_xp.
\end{aligned}
\]

The electric field is not an independent dynamic variable. Zero total current,
\(J_A+J_B-J_C=0\), gives the algebraic elimination formula

\[
 g=-\frac{D_A\partial_xc_A+D_B\partial_xc_B-D_C\partial_xc_C}
              {D_Ac_A+D_Bc_B+D_Cc_C}.
\]

Using the equilibrium closure, the two conserved equations are

\[
 \boxed{
 \begin{aligned}
  \partial_t a+\partial_x F_a&=0,
      &F_a&=J_A+J_P,\\
  \partial_t b+\partial_x F_b&=0,
      &F_b&=J_B+J_P.
 \end{aligned}}
\]

The full blocking statement is \(J_A=J_B=J_C=J_P=0\) at \(x=0,L\). In the
electroneutral, fast-reaction bulk reduction, the two boundary conditions needed
by the two conserved equations are the corresponding zero constituent fluxes,
\(F_a=F_b=0\), with the microscopic individual no-flux conditions represented by
the unresolved boundary/charge layers. These conditions conserve both global
constituent amounts.

The initial data supplied to predict are \(a(x,0),b(x,0)\), not free-ion
profiles. They are interpreted as the known piecewise-linear profiles between
mesh points, followed by the local equilibrium closure above.

## 4. What the calibration identifies

The calibration file has \(R=4\) preparations, \(X=65\) spatial points over
\([0,L]\), \(T=51\) times from 0 to 250 s, two total-constituent channels, and
independent errors with \(\sigma=0.003\ {\rm mol\,m^{-3}}\). Every preparation
contains only one cation constituent, so \(p=0\) throughout the calibration and
the mixed association closure is not needed to identify \(D\).

For an \(A\)-only preparation, \(c_A=c_C=a\). Zero current gives

\[
 J_a=J_A=-\frac{4D}{3}\,\partial_xa,
 \qquad
 \partial_ta=\frac{4D}{3}\,\partial_{xx}a.
\]

For a \(B\)-only preparation, \(c_B=c_C=b\), giving

\[
 J_b=J_B=-\frac{8D}{3}\,\partial_xb,
 \qquad
 \partial_tb=\frac{8D}{3}\,\partial_{xx}b.
\]

With no-flux ends, the cosine eigenmodes have rates

\[
 \lambda_n=\left(\frac{n\pi}{L}\right)^2,
 \qquad n=0,1,2,\ldots,
\]

so a calibration fit can evaluate the two exact modal solutions with decay
rates \((4D/3)\lambda_n\) and \((8D/3)\lambda_n\), then minimize the Gaussian
weighted objective

\[
 \chi^2(D)=\sum_{r,t,x,i\in\{A,B\}}
 \left[\frac{\widehat q_{r,i}(t,x;D)-q_{r,i}^{\rm obs}(t,x)}
 {\sigma_{r,t,x,i}}\right]^2,
 \qquad D>0.
\]

For a method-of-lines implementation on the supplied equally spaced mesh,
\(\lambda_n\) is replaced by the discrete Neumann/DCT-I eigenvalue
\[
 \mu_n=\frac{4}{\Delta x^2}
        \sin^2\left(\frac{n\pi}{2(X-1)}\right),
 \qquad \Delta x=\frac{L}{X-1},
\]
which is the mesh-consistent counterpart of the continuum rate above.

As a read-only check on the supplied data, this objective is minimized near
\(D\simeq1.00\times10^{-9}\ {\rm m^2/s}\). The implementation should still fit
the value from the records rather than hard-code this check.

## 5. Linearized equilibrium fluctuations

For a uniform mixture with prescribed positive mean totals
\(q_0=(a,b)^T\), first solve the same equilibrium closure to obtain the uniform
species vector \(c\). Define the constituent map

\[
 M=
 \begin{pmatrix}
  1&0&0&1\\
  0&1&0&1
 \end{pmatrix},
 \qquad q=Mc=(a,b)^T.
\]

### Charge-constrained ideal susceptibility

Before imposing electroneutrality, independent ideal species number fluctuations
have local covariance proportional to \(C_0=\operatorname{diag}(c)\). Conditioning
on zero charge fluctuation gives the species susceptibility

\[
 C_q=C_0-
 \frac{(C_0z)(C_0z)^T}{z^TC_0z}.
\]

The susceptibility in the measured constituent variables is therefore

\[
 \chi=MC_qM^T.
\]

This matrix includes the equilibrium partitioning between free and bound
species. It is used in the linearized thermodynamic force and hence in the mode
relaxation matrix.

### Zero-current mobility

The independent Brownian species flux amplitudes are proportional to
\(B_0=\operatorname{diag}(D_Ac_A,D_Bc_B,D_Cc_C,D_Pp)\). Projecting out the
instantaneous charge-current component, as required by the fluctuating
zero-current condition, gives

\[
 B_q=B_0-
 \frac{(B_0z)(B_0z)^T}{z^TB_0z},
 \qquad
 \Lambda=MB_qM^T.
\]

The forward and reverse reaction noises have stoichiometry
\((-1,-1,-2,+1)\), so they conserve \(q\) exactly and do not appear as a direct
source in the two measured constituent modes. Their fast rates enforce the local
equilibrium closure; the remaining measured-mode noise is the projected
diffusive noise above.

For a spatially uniform state, the linearized conserved dynamics can be written
in real space as

\[
 \partial_t\delta q
   =\partial_x\left(\Lambda\,\partial_x(\chi^{-1}\delta q)\right)
     +\text{projected noise}.
\]

For the nonzero cosine mode with harmonic \(h\),

\[
 k_h=\frac{h\pi}{L},
 \qquad
 \frac{d}{dt}u_h=-R_hu_h+\text{noise},
 \qquad
 R_h=k_h^2\Lambda\chi^{-1}.
\]

The eigenvalues of \(R_h\) are nonnegative under the stated ideal equilibrium
assumptions. The matrix need not be symmetric in the measured coordinates, so
the ordered matrix exponential must be retained.

## 6. Reported correlation normalization

The requested predictor stipulates independent ideal total-constituent number
fluctuations at equal time. Thus the equal-time covariance used for the reported
two-channel modes is

\[
 G_0=\operatorname{diag}(a,b),
\]

with zero \(A\)-\(B\) cross-covariance. This is the specified detector-model
assumption for the initial covariance; it is distinct from the association- and
charge-reduced susceptibility \(\chi\) used to set the relaxation dynamics.

For the mode definition

\[
 u_h(t)=\frac1L\int_0^L\delta q(x,t)\cos(k_hx)\,dx,
\]

the cosine norm for \(h\ge1\) is \(L/2\). The factor in the public detector
normalization cancels the \(1/(2N_AA_{\rm cs}L)\) mode variance, so the returned
matrix is

\[
 \boxed{
 S_h(t)=2N_AA_{\rm cs}L\,\mathbb E[u_h(t)u_h(0)^T]
       =e^{-tR_h}G_0.}
\]

In particular, \(S_h(0)=G_0\), time is a nonnegative lag, and the zero spatial
mode is omitted because the two global constituent totals are fixed. The method
must support integer \(h=1,\ldots,8\), totals in the stated range, and finite
nonnegative increasing time arrays through 600 s, using the same fitted \(D\) as
the mean-profile model.
