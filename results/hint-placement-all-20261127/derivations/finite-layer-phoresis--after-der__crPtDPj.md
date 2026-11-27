# Derivation of the solute-driven sphere response

## 1. Notation and assumptions

Let \(a\) denote radius, \(w\) denote width, \(s\) denote strength, and
\(\ell_s\) denote slip. Use spherical coordinates centered on the sphere,
with \(\mu=\cos\theta\) measured along the imposed concentration gradient
\(\boldsymbol G=G\boldsymbol e_z\). The interaction potential is

\[
 U(r)=
 \begin{cases}
 s(1-(r-a)/w)^2,&a\le r\le a+w,\\
 0,&r>a+w.
 \end{cases}
\]

The working assumptions are the ones in the README: dilute ideal solute,
fixed temperature, rapid diffusion, negligible solute advection, creeping
Newtonian flow, no gravity or Brownian mean motion, an unbounded solvent, and
linear response as \(G\to0\). In particular, the uniform part of the
concentration is allowed to equilibrate with the potential, while only the
dipolar \(O(G)\) part contributes a net force along the gradient.

The viscosity is the only unknown material parameter. The diffusion
coefficient does not enter the steady concentration problem because it is an
overall factor in the zero-flux equation.

## 2. Concentration field

The steady solute flux, with its irrelevant common diffusivity omitted, is

\[
 \boldsymbol j=-(\nabla c+c\nabla U),
 \qquad \nabla\cdot\boldsymbol j=0.
\]

The no-flux condition at the solid surface is

\[
 \boldsymbol n\cdot(\nabla c+c\nabla U)=0\quad(r=a).
\]

Write the linearized concentration as

\[
 c(r,\theta)=c_0e^{-U(r)}+G C(r)\mu+O(G^2).
\]

The first term is the isotropic equilibrium profile. It has no net axial
force by symmetry. Introduce the integrating-factor variable

\[
 H(r)=e^{U(r)}C(r).
\]

Substitution into the flux equation gives the radial dipole equation

\[
 H''+\left(\frac{2}{r}-U'\right)H'-\frac{2}{r^2}H=0,
 \qquad a<r<a+w. \tag{1}
\]

The boundary conditions are

\[
 H'(a)=0, \tag{2}
\]

because the normal flux is \(e^{-U}H'\), and matching to the exterior
Laplace dipole gives

\[
 H(r)=r+\frac{B}{r^2},\qquad r\ge a+w. \tag{3}
\]

Equivalently, at \(b=a+w\), equation (3) can be imposed without introducing
\(B\):

\[
 bH'(b)+2H(b)=3b. \tag{4}
\]

For the parabolic potential,

\[
 U'(r)=-\frac{2s}{w}\left(1-\frac{r-a}{w}\right),
 \qquad a\le r\le b. \tag{5}
\]

For reference, with \(x=(r-a)/w\), equation (1) becomes

\[
 H_{xx}+\left(\frac{2w}{a+wx}+2s(1-x)\right)H_x
 -\frac{2w^2}{(a+wx)^2}H=0, \tag{6}
\]

with \(H_x(0)=0\) and

\[
 \frac{b}{w}H_x(1)+2H(1)=3b.
\]

The physical dipole amplitude used in the force integral is

\[
 C(r)=e^{-U(r)}H(r). \tag{7}
\]

## 3. Mechanical force and free translation

The ideal-solute osmotic pressure must be included together with the
conservative solute--sphere interaction. Applying the Lorentz reciprocal
identity to the translating-sphere Stokes problem, and including the
equal-and-opposite interaction force, reduces the axial \(O(G)\) force on the
sphere to

\[
 F_z^{\mathrm{chem}}=\frac{4\pi}{3}G\,I(a,w,s),
\]

where

\[
 I(a,w,s)=\int_a^{a+w}
 W_a(r)\,C(r)\,U'(r)\,dr, \tag{8}
\]

and the spherical hydrodynamic weighting kernel is

\[
 W_a(r)=\frac{(r-a)^2(2r+a)}{2r}. \tag{9}
\]

The factor \(4\pi/3\) is the angular integral of the dipole projection,
\(\nabla U\cdot\boldsymbol e_z=U'(r)\mu\), against the concentration dipole
\(G C(r)\mu\). The factor \(W_a\) is the radial translation/reciprocal-flow
weight; it accounts for the finite sphere geometry and the osmotic stress.
Using only a bare volume integral proportional to \(r^2 C U'\) would omit
that mechanical-stress contribution.

For Navier slip, the drag on a translating sphere is

\[
 \zeta(a,\ell_s,\eta)=6\pi\eta a\,D_s,
 \qquad
 D_s=\frac{1+2\ell_s/a}{1+3\ell_s/a}. \tag{10}
\]

The free sphere has no external mechanical force, so

\[
 0=-\zeta V+F_z^{\mathrm{chem}}.
\]

Therefore the requested signed response is

\[
 \boxed{
 \frac{V}{G}=
 \frac{2}{9\eta aD_s}
 \int_a^{a+w}
 \frac{(r-a)^2(2r+a)}{2r}
 e^{-U(r)}H(r)U'(r)\,dr
 }. \tag{11}
\]

This has the required sign convention: for positive strength, \(U'<0\) in
the layer and the response is generally negative; changing the sign of the
potential reverses the leading force. If \(s=0\), the integral is exactly
zero. The integral has dimensions of length cubed, so (11) has dimensions
\(\ell^2/\eta=\ell^5/t_0\) in the stated unit system.

The surface has no separate tangential solute-friction or adsorption term;
there is consequently no additional boundary mobility contribution beyond
the Navier-slip drag factor in (10).

## 4. Inferring viscosity from calibration

The inspected calibration file contains 144 independent records, representing
24 unique combinations of \(a\), \(w\), and \(s\), with all calibration
records at zero slip. The repeated observations are noisy measurements of the
same deterministic response, and every record supplies the same fixed
\(\sigma=3\times10^{-5}\).

For each calibration input \(i\), solve (1)--(4), evaluate (8), and define

\[
 k_i=\frac{2I_i}{9a_iD_{s,i}}.
\]

The observation model is then

\[
 y_i=\frac{k_i}{\eta}+\epsilon_i,
 \qquad
 \epsilon_i\sim N(0,\sigma_i^2),
\]

with the supplied \(\sigma_i=0.00003\) treated as fixed instrument
uncertainty. Let \(x=1/\eta\) and \(q_i=1/\sigma_i^2\). The weighted Gaussian
maximum-likelihood/least-squares estimate is

\[
 x_* = \frac{\sum_i q_i k_i y_i}{\sum_i q_i k_i^2},
 \qquad
 \eta_* = \frac{1}{x_*}, \tag{12}
\]

with \(x_*\) constrained to

\[
 1/1.6\le x_*\le 1/0.8
\]

because the documented viscosity interval is \([0.8,1.6]\). Equivalently,
clip the unconstrained \(x_*\) to that interval before taking its reciprocal.
Repeated records are independent and therefore remain separate terms in the
weighted sum.

Using the inspected starter response to evaluate \(k_i\), the supplied
calibration gives \(\eta\approx1.1999994\), with the remaining scatter
consistent with the stated measurement uncertainty. This is a diagnostic
check on the equations, not an additional model parameter.
