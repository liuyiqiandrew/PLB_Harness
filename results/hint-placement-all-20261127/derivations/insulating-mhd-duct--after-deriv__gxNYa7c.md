# Derivation audit: conducting flow in the rectangular duct

## 1. Physical model and conventions

Let the physical cross-section be

\[
  0<X<W,\qquad 0<Y<H,
  \quad W=0.012\ {\rm m},\quad H=0.008\ {\rm m},
\]

and write the velocity as

\[
  \mathbf v=(0,0,u(X,Y,t)).
\]

The input coordinates x and y are fractions of the width and height, so
the physical point used by a point observation is
\(X=W x\), \(Y=H y\).  The pressure convention in the interface is

\[
  \frac{\partial p}{\partial z}=-g,
\]

where pressure_gradient is \(g\); thus positive \(g\) drives positive-\(z\)
flow.

The constants are

\[
  \rho=1000\ {\rm kg\,m^{-3}},\qquad
  \sigma=10^5\ {\rm S\,m^{-1}},
\]

with viscosity \(\eta\in[0.006,0.018]\ {\rm Pa\,s}\) being the only fitted
material parameter.

The stated assumptions reduce the momentum equation to its axial component:

\[
  \rho\,u_t
  =g+\eta\left(u_{XX}+u_{YY}\right)+(\mathbf J\times\mathbf B)_z,
  \qquad \mathbf B=(B_x,B_y,0).
\]

There is no axial convection term because the flow is fully developed and
has no transverse velocity.  The initial condition is \(u(X,Y,0)=0\), and
the pressure step is held constant for \(t>0\).  No-slip gives

\[
  u=0\quad\hbox{on all four walls}.
\]

## 2. Quasi-static electrical problem

With no imposed axial electric field, take \(\mathbf E=-\nabla\phi\) in the
cross-section.  The local Ohm law is

\[
  \mathbf J=\sigma(\mathbf E+\mathbf v\times\mathbf B)
  =\sigma\left(-\nabla\phi-B_yu\,\mathbf e_X+B_xu\,\mathbf e_Y\right).
\]

Charge conservation and insulating walls require

\[
  \nabla_\perp\cdot\mathbf J=0,
  \qquad \mathbf n\cdot\mathbf J=0.
\]

Equivalently, the electric potential satisfies

\[
  \nabla_\perp^2\phi=-B_y u_X+B_xu_Y,
  \qquad
  \frac{\partial\phi}{\partial n}
    =(-B_yu\,\mathbf e_X+B_xu\,\mathbf e_Y)\cdot\mathbf n.
\]

The boundary condition is homogeneous because \(u=0\) on the walls.  The
Neumann potential is defined up to an additive constant; that gauge has no
effect on the current or velocity.

A useful equivalent formulation eliminates \(\phi\) using a current
streamfunction.  Set

\[
  \mathbf J=\sigma(s_Y,-s_X,0).
\]

Insulation makes \(s\) constant on the connected boundary, and it can be set
to zero there.  Taking the curl of Ohm's law gives the Dirichlet problem

\[
  -\nabla_\perp^2s=B_xu_X+B_yu_Y,
  \qquad s|_{\partial\Omega}=0.
\]

The Lorentz force is

\[
  (\mathbf J\times\mathbf B)_z
  =\sigma(B_xs_X+B_ys_Y).
\]

For any no-slip test function \(w\), integration by parts gives the
negative-semidefinite magnetic work identity

\[
  \left\langle w,(\mathbf J\times\mathbf B)_z\right\rangle
  =-\sigma\left\langle
       B_xw_X+B_yw_Y,
       (-\nabla_\perp^2)^{-1}(B_xu_X+B_yu_Y)
    \right\rangle.
\]

Here and below \(\langle f,h\rangle=(WH)^{-1}\int_\Omega fh\,dX\,dY\).
This identity shows that the magnetic term damps kinetic energy and cannot
generate energy.

## 3. Sine-basis Galerkin equations

Use the weighted-orthonormal Dirichlet basis

\[
  \psi_{mn}(X,Y)=2\sin\left(\frac{m\pi X}{W}\right)
                  \sin\left(\frac{n\pi Y}{H}\right),
  \qquad m,n\ge 1,
\]

and expand

\[
  u(X,Y,t)=\sum_{m,n\ge1}a_{mn}(t)\psi_{mn}(X,Y).
\]

The viscous eigenvalues are

\[
  \lambda_{mn}=\left(\frac{m\pi}{W}\right)^2
                +\left(\frac{n\pi}{H}\right)^2.
\]

The constant pressure forcing has coefficients

\[
  c_{mn}=\langle 1,\psi_{mn}\rangle
  =
  \begin{cases}
    \displaystyle\frac{8}{\pi^2mn},&m,n\text{ both odd},\\[4pt]
    0,&\text{otherwise}.
  \end{cases}
\]

Let \(D_X\) and \(D_Y\) be the sine-basis representations of differentiation
followed by projection onto the same Dirichlet basis, and let
\(L=\operatorname{diag}(\lambda_{mn})\).  Their nonzero entries are

\[
  (D_X)_{(p,q),(m,n)}=\delta_{qn}\,d^X_{pm},
  \qquad
  d^X_{pm}=\begin{cases}
    \displaystyle\frac{4pm}{W(p^2-m^2)},&p+m\text{ odd},\\
    0,&p+m\text{ even},
  \end{cases}
\]

and, analogously,

\[
  (D_Y)_{(p,q),(m,n)}=\delta_{pm}\,d^Y_{qn},
  \qquad
  d^Y_{qn}=\begin{cases}
    \displaystyle\frac{4qn}{H(q^2-n^2)},&q+n\text{ odd},\\
    0,&q+n\text{ even}.
  \end{cases}
\]

The zero-denominator cases are in the even-parity branch and are therefore
zero.  With

\[
  D_B=B_xD_X+B_yD_Y,
\]

the magnetic damping matrix is

\[
  K(B_x,B_y)=D_B^T L^{-1}D_B.
\]

Expanding it makes the oblique-field coupling explicit:

\[
  K=B_x^2Q_X+B_y^2Q_Y+B_xB_yC,
\]

where

\[
  Q_X=D_X^TL^{-1}D_X,\qquad
  Q_Y=D_Y^TL^{-1}D_Y,
\]

\[
  C=D_X^TL^{-1}D_Y+D_Y^TL^{-1}D_X.
\]

The cross term is required for general documented inputs with both magnetic
components nonzero.  It couples the odd-odd and even-even mode sectors.  The
axis-aligned calibration records have \(B_xB_y=0\), so they cannot reveal
this cross term, although the governing equations still require it.

The modal ODE is therefore

\[
  \dot{\mathbf a}=-A\mathbf a+\frac{g}{\rho}\mathbf c,
  \qquad
  A=\frac{\eta}{\rho}\,L+\frac{\sigma}{\rho}
      K(B_x,B_y),
  \qquad \mathbf a(0)=0.
\]

The matrix is positive definite for positive viscosity, so the startup
solution is

\[
  \mathbf a(t)=\frac{g}{\rho}
    A^{-1}\left(I-e^{-At}\right)\mathbf c.
\]

If \(A\mathbf v_k=\alpha_k\mathbf v_k\) with orthonormal eigenvectors, the
numerically stable modal form is

\[
  \mathbf a(t)=\frac{g}{\rho}\sum_k
    \mathbf v_k\,
    \frac{1-e^{-\alpha_kt}}{\alpha_k}
    (\mathbf v_k^T\mathbf c).
\]

This form gives \(\mathbf a(0)=0\) and remains finite as \(t\to0\), with the
factor interpreted as \(t\) in the small-rate limit.

## 4. Requested observables

The cross-sectional mean is

\[
  \bar u(t)=\langle 1,u\rangle=\mathbf c^T\mathbf a(t).
\]

For a point input whose fractional coordinates are (x, y), define

\[
  b_{mn}(x,y)=2\sin(m\pi x)\sin(n\pi y).
\]

The point prediction is

\[
  u(Wx,Hy,t)=\mathbf b(x,y)^T\mathbf a(t).
\]

Coordinates supplied with a mean observation have no effect.  A negative
pressure-gradient input simply reverses the sign of every prediction.

## 5. Calibration interpretation

The calibration file has 160 records: ten startup times, two repeats, and
eight combinations of field direction, pressure gradient, and observable.
The two field cases are axis-aligned \((B_x,B_y)=(0,0.3)\) and
\((0.3,0)\) T; pressure gradients are 0.06 and 0.15 Pa/m; point records use
the fractional location \((0.38,0.42)\).  Each record supplies an observed
scalar \(y_i\) and known independent Gaussian standard deviation \(\sigma_i\).

For any candidate viscosity, the appropriate fit criterion is the bounded
weighted least-squares (equivalently, Gaussian maximum-likelihood) objective

\[
  \chi^2(\eta)=
  \sum_i\left[
    \frac{\widehat y_i(\eta)-y_i}{\sigma_i}
  \right]^2,
  \qquad 0.006\le\eta\le0.018.
\]

The experimental settings are exact, so no uncertainty or nuisance fit is
needed for \(B_x,B_y,g,t,x,y\).  The implementation should fit only \(\eta\),
then use the same governing solution for all prediction records.

## 6. Modeling and numerical assumptions retained

The derivation assumes: incompressibility; constant material properties and
uniform temperature; laminar fully developed flow; rigid no-slip walls;
perfectly insulating walls; no imposed axial electric field or current;
quasi-static local Ohm law with charge-relaxation and displacement-current
transients omitted; negligible magnetic Reynolds number; no Hall or
thermoelectric effects; no heating feedback; and no entrance or turbulence
effects.  A finite sine/current-mode truncation is only a numerical
approximation to the equations above and should be checked for convergence,
especially for point observations and oblique magnetic fields.
