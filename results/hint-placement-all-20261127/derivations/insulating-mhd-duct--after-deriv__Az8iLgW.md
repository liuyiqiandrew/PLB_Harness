# Governing-equation derivation

## 1. Geometry, variables, and assumptions

Let

\[
  0<x<W,\qquad 0<y<H,
  \qquad W=0.012\ {\rm m},\quad H=0.008\ {\rm m},
\]

and let the axial direction be \(z\). The fully developed velocity is

\[
  \boldsymbol v=u(x,y,t)\,\boldsymbol e_z,
\]

with \(u=0\) on all four walls. The density and conductivity are

\[
  \rho=1000\ {\rm kg\,m^{-3}},\qquad
  \sigma=10^5\ {\rm S\,m^{-1}},
\]

and the dynamic viscosity \(\eta\) is the single unknown shared by all
experiments. The imposed field is

\[
  \boldsymbol B=(B_x,B_y,0).
\]

The flow is independent of \(z\), has no transverse velocity, and therefore
has no convective acceleration. The pressure gradient is constant and is
defined by

\[
  \frac{\partial p}{\partial z}=-g,
\]

so positive \(g\) drives positive \(z\)-velocity. The initial condition is
\(u(x,y,0)=0\).

The quasi-static assumptions in the README imply: local Ohm's law, no
displacement current or charge-relaxation transient, no Hall or thermal
terms, constant material properties, and an imposed magnetic field that is
not altered by the flow.

## 2. Electric potential and Lorentz force

Write the electric field as \(\boldsymbol E=-\nabla\phi\), with no imposed
axial electric field and hence \(\partial_z\phi=0\). Since

\[
  \boldsymbol v\times\boldsymbol B
    =u(-B_y,B_x,0),
\]

local Ohm's law gives

\[
  \boldsymbol J
    =\sigma\left[-\nabla_{\perp}\phi+u(-B_y,B_x)\right].
\]

Charge conservation, \(\nabla\cdot\boldsymbol J=0\), gives the Neumann
problem

\[
  \Delta_{\perp}\phi
    =B_x\frac{\partial u}{\partial y}
      -B_y\frac{\partial u}{\partial x},
  \tag{1}
\]

with

\[
  \frac{\partial\phi}{\partial n}=0
  \quad\text{on every wall}.
  \tag{2}
\]

Equation (2) follows from insulating walls,
\(\boldsymbol J\cdot\boldsymbol n=0\), together with no slip, which makes
\(\boldsymbol v\times\boldsymbol B=0\) at a wall. The additive constant in
\(\phi\) is immaterial.

The current and field both lie in the cross-section, so the Lorentz force is
axial:

\[
  (\boldsymbol J\times\boldsymbol B)_z
  =\sigma\left(B_x\phi_y-B_y\phi_x-(B_x^2+B_y^2)u\right).
  \tag{3}
\]

Define the magnetic damping operator by

\[
  \mathcal M_{\boldsymbol B}u
  =(B_x^2+B_y^2)u-B_x\phi_y+B_y\phi_x,
  \tag{4}
\]

where \(\phi\) is the solution of (1)--(2). Then the axial momentum equation
is

\[
  \rho\,u_t
  =g+\eta\Delta_{\perp}u-\sigma\mathcal M_{\boldsymbol B}u.
  \tag{5}
\]

The operator is dissipative. In particular, if

\[
  \boldsymbol w=u(-B_y,B_x),
  \qquad \nabla_{\perp}^2\phi=\nabla_{\perp}\cdot\boldsymbol w,
\]

then, under the insulating boundary condition,

\[
  \langle u,\mathcal M_{\boldsymbol B}u\rangle
  =\langle |\boldsymbol w|^2\rangle
   -\langle|\nabla_{\perp}\phi|^2\rangle\ge 0.
\]

Here and below angle brackets denote cross-sectional area averages. This is
the expected magnetic braking: it can reduce the steady response but cannot
create energy.

## 3. Sine expansion and forcing

Use the no-slip basis

\[
  \psi_{mn}(x,y)
   =2\sin\left(\frac{m\pi x}{W}\right)
       \sin\left(\frac{n\pi y}{H}\right),
  \qquad m,n=1,2,\ldots,
\]

which is orthonormal under the area-average inner product. Expand

\[
  u(x,y,t)=\sum_{m,n}a_{mn}(t)\psi_{mn}(x,y).
\]

The Laplacian eigenvalues are

\[
  \lambda_{mn}=\left(\frac{m\pi}{W}\right)^2
                +\left(\frac{n\pi}{H}\right)^2,
  \qquad \Delta_{\perp}\psi_{mn}=-\lambda_{mn}\psi_{mn}.
\]

The constant pressure forcing has coefficients

\[
  f_{mn}=\langle 1,\psi_{mn}\rangle
  =
  \begin{cases}
    \displaystyle\frac{8}{\pi^2mn},&m,n\text{ both odd},\\[6pt]
    0,&\text{otherwise}.
  \end{cases}
  \tag{6}
\]

Thus only the odd--odd forcing sector is initially excited. The exact
potential elimination defines the symmetric modal magnetic matrix

\[
  (M_{\boldsymbol B})_{ij}
    =\langle\psi_i,\mathcal M_{\boldsymbol B}\psi_j\rangle,
\]

and the modal system is

\[
  \dot{\boldsymbol a}
  =\frac{g}{\rho}\boldsymbol f
   -A(\eta,\boldsymbol B)\boldsymbol a,
  \qquad
  A(\eta,\boldsymbol B)
  =\frac{\eta}{\rho}\,\operatorname{diag}(\lambda_i)
    +\frac{\sigma}{\rho}M_{\boldsymbol B}.
  \tag{7}
\]

Viscosity makes \(A\) positive definite, including when the field is zero.

For an eigen-decomposition \(A=V\operatorname{diag}(r_k)V^T\), the zero-start
solution is

\[
  \boldsymbol a(t)
  =\frac{g}{\rho}
    V\operatorname{diag}\left(
      \frac{1-e^{-r_kt}}{r_k}
    \right)V^T\boldsymbol f.
  \tag{8}
\]

The expression is evaluated continuously at \(t=0\), where the factor is
zero, and tends to \(1/r_k\) at long times.

## 4. Requested observables

For a mean reading,

\[
  U_{\rm mean}(t)=\langle u\rangle
  =\boldsymbol f^T\boldsymbol a(t).
  \tag{9}
\]

For a point reading, the input \(x,y\) are fractions of the width and height;
the physical coordinates are \(xW,yH\). Define

\[
  h_{mn}(x,y)=2\sin(m\pi x)\sin(n\pi y),
  \tag{10}
\]

then

\[
  U_{\rm point}(x,y,t)=\boldsymbol h(x,y)^T\boldsymbol a(t).
  \tag{11}
\]

Mean-reading coordinates are ignored. The final prediction is therefore
linear in \(g\), has units of m/s, and changes sign with \(g\).

## 5. Component mapping and the oblique-field caveat

For an axis-aligned field, the potential problem separates into the two
families of Neumann cosine modes. In the same sine basis, write

\[
  M_{\boldsymbol B}^{\rm sep}
    =B_x^2Q_x+B_y^2Q_y.
  \tag{12}
\]

Here \(Q_x\) is generated by the \(y\)-derivative source from the \(B_x\)
component; it couples sine modes with the same \(n\) and sums over Neumann
cosine modes in \(x\). Likewise \(Q_y\) is generated by the \(x\)-derivative
source from \(B_y\); it couples modes with the same \(m\) and sums over
Neumann cosine modes in \(y\). If \(D_x\) is the derivative-overlap matrix
between sine and cosine modes in \(x\), and \(K\) is the positive Neumann
Laplacian eigenvalue matrix, the structure is

\[
  Q_x=D_x^T K^{-1}D_x,
  \qquad Q_y=D_y^T K^{-1}D_y,
  \tag{13}
\]

with the appropriate fixed-\(n\) or fixed-\(m\) blocks. These matrices are
positive semidefinite. Modes outside the even-\(m+n\) sector are not forced;
the separated operators preserve that sector.

For the full two-dimensional Neumann problem and a genuinely oblique field,
eliminating \(\phi\) from (1) can also produce a \(B_xB_y\) cross operator.
The calibration file contains only \((B_x,B_y)=(0,0.3)\) and \((0.3,0)\), so
those records cannot identify or validate that cross term. The starter uses
(12), i.e. the axis-aligned/separated modal convention. This convention is
consistent with all calibration orientations, but it is an additional
modeling choice for predictions with both field components nonzero; the exact
PDE specification is (1)--(7).

## 6. Viscosity calibration

For each calibration record \(i\), use its exact experimental settings in
(8)--(11) to obtain \(\widehat U_i(\eta)\). The documented independent
Gaussian errors give the negative-log-likelihood, up to a constant,

\[
  \chi^2(\eta)
   =\sum_i\left[
      \frac{\widehat U_i(\eta)-U_i^{\rm measured}}
           {\sigma_i}
    \right]^2,
  \qquad 0.006\le\eta\le0.018.
  \tag{14}
\]

fit should select the bounded minimizer of (14), assign it to
self.viscosity, and return self. The supplied data contain 160 records,
all with \(\sigma=2.56841646939444\times10^{-7}\ {\rm m/s}\), at two pressure
gradients, two axis-aligned field orientations, two observable types, and
ten times. A diagnostic minimization using the starter's finite modal
convention places the viscosity near \(1.00\times10^{-2}\ {\rm Pa\,s}\); the
precise value depends on modal truncation and is not a replacement for the
bounded fit.
