# Derivation of the solute-driven sphere response

## 1. Notation and assumptions

Let

- `a` be the sphere radius (`radius`),
- `w` be the interaction width (`width`),
- `s` be the dimensionless interaction strength (`strength`),
- `b` be the Navier slip length (`slip`), and
- `eta` be the unknown dynamic viscosity.

Use the sphere centre as origin, choose the imposed concentration gradient in
the `+z` direction, and write `r` for the centre-to-solute distance and
`zeta = cos(theta) = z/r`.  The surface gap is `q = r-a`.  The potential is

\[
 U(r) = s\left(1-\frac{r-a}{w}\right)^2,
 \qquad a\leq r\leq R=a+w,
\]

and is zero for `r>R`.  Its derivative in the interaction layer is

\[
 U'(r)=-\frac{2s}{w}\left(1-\frac{r-a}{w}\right).
\]

The assumptions used below are: dilute ideal solute; fixed temperature;
negligible solute advection; steady diffusion; no solute reaction or
tangential surface transport; incompressible creeping Newtonian flow; an
unbounded solvent at rest at infinity; and linear response to the imposed
gradient.  The sphere is force-free except for the hydrodynamic traction and
the reaction to the solute interaction.  The ideal-solute osmotic pressure is
included in the total isotropic solution pressure.

## 2. Linearized solute problem

With `U` measured in `k_B T`, the rapid-diffusion flux is, up to the solute
diffusivity,

\[
 \mathbf J=-D\left(\nabla c+c\nabla U\right),
 \qquad \nabla\mathbin{\cdot}\mathbf J=0.
\]

The zeroth-order equilibrium concentration is

\[
 c_{\rm eq}(r)=c_0e^{-U(r)}.
\]

Write the first-order response to a gradient `G` as

\[
 c(r,\theta)=c_0e^{-U(r)}+G e^{-U(r)}y(r)\cos\theta+O(G^2).
\]

This representation is useful because

\[
 \nabla c+c\nabla U
 =e^{-U}\nabla\left(c e^U\right),
\]

so the first-order unknown `y` obeys the transformed Laplace equation

\[
 \frac{1}{r^2}\frac{d}{dr}\left(r^2e^{-U}y'\right)
 -\frac{2e^{-U}}{r^2}y=0,
\]

or equivalently

\[
 y''+\left(\frac{2}{r}-U'(r)\right)y'-\frac{2}{r^2}y=0.
 \tag{1}
\]

The no-normal-flux condition at the solute-excluding sphere is

\[
 (\partial_r c+cU')_{r=a}=0
 \quad\Longrightarrow\quad y'(a)=0. 
 \tag{2}
\]

Outside the interaction layer, `U=0`, so the `l=1` solution is

\[
 y(r)=A r+B/r^2.
\]

The far-field condition `c-c_0 -> G r cos(theta)` fixes `A=1`.  Therefore,
at `R=a+w`, matching to the exterior solution can be imposed as

\[
 R y'(R)+2y(R)=3R. 
 \tag{3}
\]

Equations (1)--(3) uniquely determine the concentration response per unit
gradient.  In the dimensionless coordinate

\[
 x=\frac{r-a}{w},
\]

the equation used for numerical solution is

\[
 y_{xx}+
 \left(\frac{2w}{a+wx}+2s(1-x)\right)y_x
 -\frac{2w^2}{(a+wx)^2}y=0,
 \qquad 0\leq x\leq1,
 \tag{4}
\]

with `y_x(0)=0` and

\[
 \frac{R}{w}y_x(1)+2y(1)=3R.
\]

The diffusivity `D` and bulk concentration `c0` do not appear in the
normalized response: `D` cancels from the steady homogeneous equation, while
the isotropic `c0` contribution cannot produce a translation at first order
in `G`.

## 3. Hydrodynamic/interaction force

Let the sphere velocity relative to the distant solvent be

\[
 \mathbf V=V\,\mathbf e_z.
\]

The Navier condition is imposed on the actual sphere surface, with no
penetration and tangential relative velocity equal to
`(b/eta)` times the tangential traction.  The drag on a sphere translating
through an otherwise quiescent solvent is

\[
 \mathbf F_{\rm drag}=-\zeta\mathbf V,
 \qquad
 \zeta=6\pi\eta a\,\chi,
 \qquad
 \chi=\frac{1+2b/a}{1+3b/a}. 
 \tag{5}
\]

The Lorentz reciprocal theorem, using the unit-translation Stokes solution
with the same impermeability/slip condition and including the ideal osmotic
pressure in the total stress, gives the first-order interaction force on the
sphere in the gradient direction:

\[
 \frac{F_{\rm int,z}}{G}
 =\frac{4\pi}{3}\int_a^R W(r)e^{-U(r)}y(r)U'(r)\,dr,
 \tag{6}
\]

where the radial weighting is

\[
 W(r)=\frac{(r-a)^2(2r+a)}{2r}
 =r^2\left(1-\frac{3a}{2r}+\frac{a^3}{2r^3}\right). 
 \tag{7}
\]

The weighting is not simply the volume element `r^2`: it is the result of
the hydrodynamic reciprocal problem and the osmotic-pressure contribution.
The sign follows directly from `U'`: for a repulsive positive `s`, `U'<0`
inside the layer, producing a response opposite to `G`.

Force-free motion gives

\[
 0=-\zeta V+F_{\rm int,z}.
\]

Combining (5) and (6), define the viscosity-independent response factor

\[
 K(a,w,s,b)=
 \frac{2}{9a\chi}
 \int_a^{a+w}
 \frac{(r-a)^2(2r+a)}{2r}
 e^{-U(r)}y(r)U'(r)\,dr.
 \tag{8}
\]

Then the requested prediction is

\[
 \boxed{\frac{V}{G}=\frac{K(a,w,s,b)}{\eta}}. 
 \tag{9}
\]

This has the stated units: the integral in (8) contributes the geometric
length powers, and division by the viscosity produces `ell^5/t0` per unit
concentration gradient.  If `s=0`, then `U'=0` and the response is exactly
zero.

Slip affects (9) through the hydrodynamic resistance factor `chi`.  It does
not affect (1)--(4), because advection is neglected and the prescribed
potential is radial with no additional tangential solute friction.

## 4. Inferring the viscosity from calibration

For calibration record `i`, solve the geometry/interaction problem to obtain
`K_i`, and let the measured response be `v_i` with stated independent
uncertainty `sigma_i`.  The Gaussian maximum-likelihood estimate is the
weighted least-squares minimizer

\[
 \widehat\eta
 =\arg\min_{\eta\in[0.8,1.6]}
 \sum_i\frac{(K_i/\eta-v_i)^2}{\sigma_i^2}. 
 \tag{10}
\]

Equivalently, with `q=1/eta`, first minimize the quadratic in `q`:

\[
 \widehat q_0=
 \frac{\sum_i K_i v_i/\sigma_i^2}
      {\sum_i K_i^2/\sigma_i^2},
 \qquad \widehat\eta_0=1/\widehat q_0,
 \tag{11}
\]

then enforce the documented viscosity interval if the unconstrained result
falls outside it.  For the supplied calibration records, the common ratio
`K_i/v_i` is consistent with `eta` approximately `1.2`; repeated records are
independent noisy measurements and should all enter (10).
