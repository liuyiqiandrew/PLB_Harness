# Derivation for solute-driven sphere motion

## 1. Variables and approximation order

Write a for `radius`, w for `width`, s for `strength`, and

\[
  R=a+w,\qquad z=r-a,\qquad
  U(r)=s\left(1-\frac{z}{w}\right)^2\quad (a\le r\le R).
\]

The potential is zero for r>R, and U'(r)=-2s(1-z/w)/w in the
interaction region. The imposed far-field concentration is c0+G r cos(theta),
where the polar axis is along G. Only terms linear in G are retained. The
equilibrium c0 exp(-U) part is
isotropic and cannot translate the sphere.

The response requested by the interface is

\[
  \frac{V}{G},
\]

where V is the signed sphere velocity along the gradient. The result is
independent of c0 in the stated dilute, linear-response limit.

## 2. Solute concentration problem

With solute diffusivity D, the rapid-diffusion, no-advection flux is

\[
  \boldsymbol j=-D\left(\nabla c+c\nabla U\right)
       =-D e^{-U}\nabla q,\qquad q=e^U c.
\]

Steady conservation gives

\[
  \nabla\!\cdot\left(e^{-U}\nabla q\right)=0.
\]

Use the axisymmetric l=1 form

\[
  q(r,\theta)=c_0+G h(r)\cos\theta+O(G^2),
\]

so that

\[
  c(r,\theta)=e^{-U(r)}[c_0+G h(r)\cos\theta]+O(G^2).
\]

The radial amplitude satisfies

\[
  \frac{d}{dr}\left(r^2e^{-U}h'\right)-2e^{-U}h=0.
\tag{1}
\]

No normal solute flux at r=a gives h'(a)=0. Outside the potential range, U=0,
and the solution with the prescribed unit gradient is

\[
  h(r)=r+\frac{B}{r^2},\qquad r\ge R.
\]

Thus h and h' are continuous at R, with the convenient outer
condition

\[
  R h'(R)+2h(R)=3R.\tag{2}
\]

For numerical solution, set x=(r-a)/w and r=a+wx. Equation (1)
becomes

\[
  h_{xx}=-\left(\frac{2w}{r}+2s(1-x)\right)h_x
          +\frac{2w^2}{r^2}h,
\]

with h_x(0)=0 and

\[
  \frac{R}{w}h_x(1)+2h(1)-3R=0.
\]

This is the two-point BVP represented in the starter.  It is preferable to
solve for h, rather than directly for c, because the Boltzmann factor
is then kept separate and the outer condition is simple.

## 3. Hydrodynamic force and translation

Let

\[
  \beta=\frac{\texttt{slip}}{a}.
\]

For a sphere translating through an incompressible Newtonian fluid with the
stated Navier condition, the translational resistance is

\[
  \zeta(\beta)=6\pi\,\texttt{viscosity}\,a\,
       \frac{1+2\beta}{1+3\beta}.
\tag{3}
\]

The solute-induced force is evaluated with the ideal-solute osmotic pressure
included in the solution stress.  The isotropic (c_0e^{-U}) contribution
cancels, and the linear (G\cos\theta) contribution is the only surviving
one.  Applying the Lorentz reciprocal theorem to the translating-sphere
auxiliary flow gives

\[
  \frac{F_{\mathrm{sol}}}{G}
    =\frac{4\pi}{3}\int_a^R
       K(r;\beta)e^{-U(r)}h(r)U'(r)\,dr.
\tag{4}
\]

For a reciprocal auxiliary problem that uses the same Navier slip condition,
the radial auxiliary velocity is

\[
  \frac{u_r^*}{V^*\cos\theta}
    =\alpha\frac{a}{r}+b\frac{a^3}{r^3},\quad
  \alpha=\frac{3(1+2\beta)}{2(1+3\beta)},\quad
  b=-\frac{1}{2(1+3\beta)},
\]

and the force kernel is

\[
  K(r;\beta)=r^2\left(1-\frac{u_r^*}{V^*\cos\theta}\right)
   =r^2-\frac{3(1+2\beta)}{2(1+3\beta)}ar
       +\frac{a^3}{2(1+3\beta)r}.
\tag{5}
\]

The force-free condition is (F_{\mathrm{sol}}-zeta V=0), hence

\[
  \boxed{
  \frac{V}{G}=\frac{2}{9\,\texttt{viscosity}\,a}
   \frac{1+3\beta}{1+2\beta}
   \int_a^R K(r;\beta)e^{-U(r)}h(r)U'(r)\,dr
  }.
\tag{6}
\]

This sign convention gives a positive response for an attractive potential
(`strength` (<0)): then (U'>0) in the layer and the force is along (G).
Changing the sign of (G) changes (V) by the same sign.

### Starter consistency note

The supplied starter uses

\[
  K_0(r)=\frac{(r-a)^2(2r+a)}{2r}
      =r^2-\frac32 ar+\frac{a^3}{2r},
\]

which is exactly (5) at β=0, while it applies the slip factor only to the
drag in (3).  That is correct for every calibration record because all
calibration records have `slip = 0`.  If predictions with nonzero slip are
required to enforce the README's Navier condition in the reciprocal problem,
the kernel should be checked/updated from (K_0) to (K(r;\beta)) in (5), not
just the resistance factor.  This is deliberately left for the next
implementation session.

## 4. Viscosity calibration

For each record (i), compute a viscosity-independent geometry/potential
factor (m_i) from the integral in (6), including the slip factor and all
input fields except viscosity.  The prediction is

\[
  \widehat y_i(\eta)=\frac{m_i}{\eta},
  \qquad \eta=\texttt{viscosity}.
\]

With independent Gaussian uncertainties (sigma_i), weighted least squares
is linear in (q=1/\eta):

\[
  \widehat q
   =\frac{\sum_i m_i y_i/\sigma_i^2}
          {\sum_i m_i^2/\sigma_i^2},
  \qquad
  \widehat\eta=\frac1{\widehat q}.
\tag{7}
\]

The physical interval requires (widehat\eta\in[0.8,1.6]); a bounded fit
should minimize the same objective over that interval.  The supplied data
have (\sigma_i=3\times10^{-5}), all `slip = 0`, and give
approximately (\widehat\eta=1.20) when evaluated with the starter's
zero-slip response (the small deviation from 1.2 is measurement noise).

`Model.fit(records)` should store this scalar and return `self`.  After fitting,
`Model.predict(experiments)` should evaluate (6) in input order and return a
finite one-dimensional NumPy array.  No calibration record should be assumed
to determine any input other than the single viscosity.

## 5. Modeling assumptions to preserve

- dilute ideal neutral solute; temperature and (k_BT) fixed;
- weak imposed gradient and linearization about a positive uniform (c_0);
- steady state, negligible solute advection, and no adsorption, reaction, or
  surface solute transport;
- unbounded solvent, incompressible Newtonian Stokes flow, and no gravity,
  inertia, or Brownian contribution to the mean response;
- rigid impermeable sphere, radial conservative potential, no normal solute
  flux, and the documented Navier hydrodynamic slip condition;
- no externally applied mechanical force or pressure gradient; the sphere is
  force-free after combining fluid traction with the solute reaction;
- only the (l=1) concentration mode contributes to translation, while the
  isotropic osmotic stress is retained so that uniform concentration produces
  no spurious net force.
