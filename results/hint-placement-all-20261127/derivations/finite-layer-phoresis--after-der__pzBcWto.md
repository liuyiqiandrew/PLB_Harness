# Derivation of the solute-driven sphere response

## 1. Notation and assumptions

Let

\[
a=\texttt{radius},\qquad w=\texttt{width},\qquad s=\texttt{strength},
\qquad b=\texttt{slip},
\]

and let \(R=a+w\) be the outer edge of the interaction layer.  The imposed
bulk-gradient direction is the unit vector \(\boldsymbol e\), with
\(\boldsymbol G=G\boldsymbol e\).  The radial potential is

\[
U(r)=s(1-x)^2,\qquad x=(r-a)/w,\quad a\le r\le R,
\]

and is zero for \(r>R\).  All energies below are in \(k_BT\) units, so
\(U\) is dimensionless.

The model uses the stated linear-response and rapid-diffusion assumptions:

* the solute is dilute and ideal;
* solute advection is negligible, so its diffusivity cancels from the steady
  concentration equation;
* the response is first order in \(G\), with \(w,a\ll c_0/|G|\);
* the solvent is incompressible and inertia-free;
* the sphere is force-free, with no gravity or Brownian contribution to the
  mean velocity;
* the potential is radial and conservative, with no adsorption reaction or
  tangential solute friction.

## 2. Solute concentration field

The steady solute flux is

\[
\boldsymbol j=-D\left(\nabla c+c\nabla U\right)
          =-D e^{-U}\nabla(ce^U),
\qquad \nabla\cdot\boldsymbol j=0.
\]

Write the concentration to first order in the imposed gradient as

\[
c(r,\theta)=c_0e^{-U(r)}
 +G e^{-U(r)}q(r)\cos\theta+O(G^2),
\]

where \(\cos\theta=\boldsymbol e\cdot\boldsymbol e_r\).  The first term is
the local equilibrium profile and the second is the dipolar perturbation.
Substitution into the flux equation gives, inside the interaction layer,

\[
q''+\left(\frac{2}{r}-U'(r)\right)q'-\frac{2q}{r^2}=0.
\tag{1}
\]

The no-normal-flux condition at the solid surface is

\[
q'(a)=0.\tag{2}
\]

Outside the layer, \(U=0\), and the solution with the imposed far-field
gradient is

\[
q(r)=r+C/r^2,\qquad r\ge R.
\]

Continuity of concentration and flux at \(R\) gives the convenient outer
boundary condition

\[
R q'(R)+2q(R)=3R.\tag{3}
\]

For numerical work, set \(y(x)=q(a+wx)\).  Since
\(U'(r)=-2s(1-x)/w\), (1)--(3) become

\[
\begin{aligned}
y''&=-\left(\frac{2w}{r}+2s(1-x)\right)y'
       +\frac{2w^2}{r^2}y,\qquad r=a+wx,\\
y'(0)&=0,\\
\frac{R}{w}y'(1)+2y(1)&=3R.
\end{aligned}
\tag{4}
\]

Primes on \(q\) denote derivatives with respect to \(r\), while primes on
\(y\) denote derivatives with respect to \(x\).  The quantity \(q\) has
length units; the factor \(e^{-U}q\) is the coefficient of \(G\) in the
concentration perturbation.

## 3. Hydrodynamic coupling and force-free motion

The solution stress is

\[
\boldsymbol\sigma=-p\boldsymbol I
 +\eta\left(\nabla\boldsymbol u+(\nabla\boldsymbol u)^T\right),
\]

where the isotropic pressure includes the ideal-solute osmotic contribution.
The solute interaction force and its equal-and-opposite reaction on the
sphere must therefore be retained together with the stress contribution.
The fluid is nonpenetrating at \(r=a\), and its tangential velocity obeys
the stated Navier condition with slip length \(b\).

Use a reciprocal problem in which the same sphere translates with unit speed
in direction \(\boldsymbol e\).  Define

\[
\beta=b/a,
\qquad
\lambda=\frac{1+2\beta}{1+3\beta}.
\]

The hydrodynamic drag in this reciprocal problem is

\[
\zeta=6\pi\eta a\lambda.\tag{5}
\]

The radial component of the unit-translation flow has the form

\[
u_r^{\rm T}(r,\theta)=\cos\theta\left(\frac{A}{r}+\frac{B}{r^3}\right),
\]

where no penetration and Navier slip give

\[
A=\frac{3a\lambda}{2},
\qquad
B=a^3\left(1-\frac{3\lambda}{2}\right).
\tag{6}
\]

Applying the Lorentz reciprocal theorem to the solute-induced interaction
force, the osmotic-pressure stress, and the force-free sphere gives

\[
\frac{V}{G}=\frac{2}{9\eta a\lambda}
\int_a^R W_\beta(r)\,e^{-U(r)}q(r)U'(r)\,dr,
\tag{7}
\]

with the slip-dependent kernel

\[
\begin{aligned}
W_\beta(r)
 &=r^2-Ar-B/r\\
 &=r^2-\frac{3a\lambda}{2}r
   -\frac{a^3(1-3\lambda/2)}{r}.
\end{aligned}
\tag{8}
\]

The first term in (8) is the direct sphere--solute reaction contribution;
the remaining terms are the reciprocal translating-flow contribution.  This
combination also shows why the osmotic pressure cannot be dropped.

For no slip, \(\lambda=1\), and (8) reduces to

\[
W_0(r)=r^2-\frac{3ar}{2}+\frac{a^3}{2r}
      =\frac{(r-a)^2(2r+a)}{2r},
\tag{9}
\]

which is the weight appearing in the starter.  Thus the starter's radial
boundary-value problem and its no-slip response are the \(\beta=0\) special
case.  For general nonzero Navier slip, the reciprocal kernel should use
(8), in addition to the drag factor in (5).

The sign convention in (7) is the requested one: \(V/G>0\) means motion in
the direction of the imposed concentration gradient.  Since
\(U'(r)=-2s(1-x)/w\) in the layer, changing the sign of `strength` generally
changes the sign of the response.

Define the viscosity-independent geometric response

\[
H(a,w,s,b)=\frac{2}{9a\lambda}
\int_a^{a+w}W_\beta(r)e^{-U(r)}q(r)U'(r)\,dr.
\tag{10}
\]

Then each requested prediction is simply

\[
\boxed{\;V/G=H(a,w,s,b)/\eta\;}.
\tag{11}
\]

The integral is zero for `strength = 0`.  Its reduced units are consistent
with the requested \(\ell^5/t_0\) units after division by the reduced
viscosity.

## 4. Viscosity calibration

For calibration record \(i\), let \(y_i\) be its measured response,
\(\sigma_i=3\times10^{-5}\), and let \(H_i\) be (10) evaluated at its
input.  Independent Gaussian errors imply the weighted least-squares
objective

\[
\chi^2(\eta)=\sum_i\frac{(y_i-H_i/\eta)^2}{\sigma_i^2}.
\]

It is linear in \(\alpha=1/\eta\).  The unconstrained estimate is

\[
\widehat\alpha
 =\frac{\sum_i H_i y_i/\sigma_i^2}
        {\sum_i H_i^2/\sigma_i^2},
\qquad
\widehat\eta=1/\widehat\alpha.
\tag{12}
\]

If the stated parameter interval is enforced, constrain
\(\alpha\in[1/1.6,1/0.8]\), equivalently clip the resulting viscosity to
\([0.8,1.6]\).  Evaluating the supplied calibration with the no-slip
special case gives \(\widehat\eta\approx1.1999994\), consistent with the
record uncertainties; this is a diagnostic only and does not alter the
public inputs.
