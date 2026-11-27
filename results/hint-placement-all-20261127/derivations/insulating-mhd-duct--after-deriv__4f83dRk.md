# Derivation for conducting flow in the insulating rectangular duct

## 1. Model and assumptions

The duct cross section is

\[
\Omega=(0,W)\times(0,H),\qquad W=0.012\ {\mathrm{m}},\quad H=0.008\ {\mathrm{m}},
\]

and the velocity is assumed to be fully developed and axial:

\[
\mathbf v(x,y,t)=u(x,y,t)\,\mathbf e_z.
\]

All fields are independent of \(z\). The pressure gradient convention in the
interface is

\[
\frac{\partial p}{\partial z}=-g,
\]

so the pressure force in the \(+z\) direction is \(g\). The material
constants are

\[
\rho=1000\ {\mathrm{kg\,m^{-3}}},\qquad \sigma=10^5\ {\mathrm{S\,m^{-1}}},
\]

with viscosity \(\eta\in[0.006,0.018]\ {\mathrm{Pa\,s}}\) shared by every
calibration record and prediction. The magnetic field is constant,

\[
\mathbf B=(B_x,B_y,0).
\]

The stated approximations imply:

* incompressibility and the fully developed ansatz eliminate transverse flow
  and convective acceleration;
* the magnetic Reynolds number is negligible, so \(\mathbf B\) is prescribed;
* charge relaxation and displacement-current transients are neglected, so
  charge conservation is imposed instantaneously;
* there is no imposed axial electric field, and Hall and thermoelectric terms
  are absent;
* the fluid starts from rest, \(u(x,y,0)=0\);
* no slip gives \(u=0\) on all four walls;
* electrical insulation gives \(\mathbf n\cdot\mathbf J=0\) on all four walls.

The calibration file contains 160 scalar observations: two copies of an
80-setting grid. The settings use the two axis-aligned fields
\((B_x,B_y)=(0,0.3)\) and \((0.3,0)\) T, two pressure gradients, ten times,
and both mean and point observations at the stated point fractions. Each
record supplies an independent Gaussian standard deviation (the supplied
records use the same value). This supports estimating the one unknown
viscosity from the transient response; it does not justify treating the
settings as noisy.

## 2. Quasistatic electrical problem

Use an electrostatic potential \(\phi(x,y,t)\), with the additive gauge fixed
arbitrarily, and the local Ohm law

\[
\mathbf J=\sigma\left(-\nabla\phi+\mathbf v\times\mathbf B\right).
\]

Because

\[
\mathbf v\times\mathbf B=(-B_yu,\ B_xu,\ 0),
\]

the in-plane current is

\[
J_x=\sigma(-\phi_x-B_yu),\qquad
J_y=\sigma(-\phi_y+B_xu),
\]

and \(J_z=0\) under the no-axial-field assumption. Instantaneous charge
conservation, \(\nabla\cdot\mathbf J=0\), gives the Neumann problem

\[
\Delta_\perp\phi=B_xu_y-B_yu_x,
\]

\[
\partial_n\phi=\mathbf n\cdot(\mathbf v\times\mathbf B)=0
\quad\hbox{on }\partial\Omega,
\]

where the last equality uses no slip. A zero-area-mean gauge, for example,
removes the arbitrary constant. The Neumann compatibility condition holds
because the right side is a divergence and the motional velocity vanishes on
the boundary.

The axial Lorentz force is

\[
(\mathbf J\times\mathbf B)_z
 =\sigma\left(-B_y\phi_x+B_x\phi_y-(B_x^2+B_y^2)u\right).
\]

This expression is nonlocal in \(u\), since \(\phi\) must be solved across
the entire cross section at every time.

## 3. A positive magnetic damping operator

For numerical work it is useful to eliminate \(\phi\) in favor of a current
streamfunction. Define \(h\) by

\[
\frac{\mathbf J}{\sigma}=(h_y,-h_x,0).
\]

This automatically enforces current conservation. Insulation makes \(h\)
constant along the connected boundary; choose that constant to be zero. The
curl of Ohm's law then gives the Dirichlet problem

\[
-\Delta_\perp h=B_xu_x+B_yu_y\quad\hbox{in }\Omega,
\qquad h=0\quad\hbox{on }\partial\Omega.
\]

Let \(K=-\Delta_\perp\) with homogeneous Dirichlet boundary conditions. Then

\[
h=K^{-1}\left(B_xu_x+B_yu_y\right),
\]

and the Lorentz force can be written as

\[
(\mathbf J\times\mathbf B)_z
 =\sigma(B_xh_x+B_yh_y)=-\sigma\,\mathcal M_{\mathbf B}u,
\]

where

\[
\boxed{\mathcal M_{\mathbf B}u
 =-\mathbf B_\perp\cdot\nabla_\perp
 K^{-1}\left(\mathbf B_\perp\cdot\nabla_\perp u\right)}.
\]

The operator is self-adjoint and positive semidefinite in the area inner
product \(\langle f,q\rangle_A=(WH)^{-1}\int_\Omega fq\,dA\), because

\[
\langle u,\mathcal M_{\mathbf B}u\rangle_A
 =\langle \nabla_\perp h,\nabla_\perp h\rangle_A\ge 0.
\]

Thus the magnetic term always removes kinetic energy; it cannot be modeled as
an independent signed forcing.

For a sine basis satisfying no slip, the matrix entries are

\[
\langle\psi_i,\mathcal M_{\mathbf B}\psi_j\rangle_A
 =\left\langle
 (B_x\partial_x+B_y\partial_y)\psi_i,
 K^{-1}(B_x\partial_x+B_y\partial_y)\psi_j
 \right\rangle_A.
\]

Consequently, the matrix contains the three contributions

\[
B_x^2Q_{xx}+B_xB_y(Q_{xy}+Q_{yx})+B_y^2Q_{yy}.
\]

The cross contribution is required for a general oblique field. It happens
not to appear in the axis-aligned calibration settings. For an oblique field,
retaining only separate \(B_x^2\) and \(B_y^2\) terms is not the governing
operator. The cross term can couple sine modes that are absent when the field
has only one component.

## 4. Unsteady momentum equation

The axial Navier--Stokes equation has no nonlinear term under the fully
developed ansatz. Substitution of the Lorentz force gives

\[
\rho\,u_t=g+\eta\Delta_\perp u-\sigma\mathcal M_{\mathbf B}u,
\]

with

\[
u|_{\partial\Omega}=0,qquad u(x,y,0)=0.
\]

Equivalently, define the positive operator

\[
\mathcal A_\eta(\mathbf B)
 =\frac{\eta}{\rho}K+\frac{\sigma}{\rho}\mathcal M_{\mathbf B}.
\]

Then the initial-value problem is

\[
u_t+\mathcal A_\eta(\mathbf B)u=\frac{g}{\rho}\,1_\Omega,
\qquad u(0)=0.
\]

The exact operator form of the solution is

\[
u(t)=\frac{g}{\rho}
\mathcal A_\eta^{-1}
\left(I-e^{-t\mathcal A_\eta}\right)1_\Omega
 =\frac{g}{\rho}\int_0^t
 e^{-(t-s)\mathcal A_\eta}1_\Omega\,ds.
\]

This makes the required behavior explicit: the prediction is zero at
\(t=0\), is linear in signed \(g\), and approaches the magnetically damped
steady solution as time grows.

For a finite sine expansion, use

\[
\psi_{mn}(x,y)=2\sin(m\pi x/W)\sin(n\pi y/H),
\]

which is orthonormal under \(\langle\cdot,\cdot\rangle_A\). Its viscous
eigenvalue is

\[
\lambda^{(v)}_{mn}=\frac{\eta}{\rho}
\left[(m\pi/W)^2+(n\pi/H)^2\right].
\]

The constant pressure forcing has coefficient

\[
f_{mn}=\langle 1,\psi_{mn}\rangle_A
 =\begin{cases}
 \displaystyle\frac{8}{\pi^2mn},&m,n\text{ odd},\\[4pt]
 0,&\text{otherwise}.
 \end{cases}
\]

After assembling the full symmetric matrix for \(\mathcal A_\eta\), the
coefficient vector is obtained from the matrix exponential or, if
\(\mathcal A_\eta=V\operatorname{diag}(r_k)V^T\), from

\[
a_k(t)=\frac{g}{\rho}
 \frac{1-e^{-r_kt}}{r_k}\,(V^Tf)_k.
\]

The stable evaluation at very small \(r_kt\) is the continuous limit
\((1-e^{-r_kt})/r_k\to t\).

## 5. Requested observables and calibration

For a mean observation,

\[
L_{\rm mean}[u]=\frac1{WH}\int_\Omega u\,dA.
\]

For a point observation, with the interface fractions converted to physical
coordinates,

\[
x_*=xW,\qquad y_*=yH,
\qquad L_{\rm point}[u]=u(x_*,y_*).
\]

The prediction for record \(i\) is therefore

\[
\widehat z_i(\eta)=L_i\left[u(\,\cdot\,,t_i;
 g_i,B_{x,i},B_{y,i},\eta)\right].
\]

Coordinates supplied with a mean record do not affect \(L_i\).

The stated measurement model is

\[
z_i=\widehat z_i(\eta)+\epsilon_i,
\qquad \epsilon_i\sim N(0,s_i^2),
\]

with independent known \(s_i=\texttt{sigma}\) and exact experimental
settings. Thus the one-parameter fit is the bounded weighted least-squares
or equivalent Gaussian maximum-likelihood problem

\[
\boxed{\widehat\eta
 =\underset{0.006\le\eta\le0.018}{\arg\min}\;
 \sum_i\left(\frac{\widehat z_i(\eta)-z_i}{s_i}\right)^2.}
\]

No implementation choice changes these equations; truncation and numerical
linear algebra only approximate the operator solution and should be checked
for convergence against the calibration residuals.
