# Derivation audit: solute-driven translation of a sphere

## 1. Notation and assumptions

Let

- \(a\) be the sphere radius,
- \(w\) be the interaction width,
- \(\kappa\) be strength,
- \(b\) be the Navier slip length, and
- \(\mu\) be the unknown dynamic viscosity.

The imposed concentration gradient is \(\boldsymbol G=G\boldsymbol e_z\). The requested scalar is \(V/G\), where \(V\) is the sphere velocity along \(\boldsymbol e_z\). Energies are measured in \(k_BT\), so the dimensionless potential is

\[
 U(r)=
 \begin{cases}
 \kappa(1-(r-a)/w)^2,&a\le r\le a+w,\\
 0,&r>a+w.
 \end{cases}
\]

The assumptions used below are exactly the leading dilute, rapid-diffusion, linear-response limit stated in the brief:

1. The solute is ideal and sufficiently dilute that its chemical potential is \(\log c+U\).
2. Solute advection, inertia, gravity, Brownian mean motion, adsorption, and surface transport are neglected.
3. The solvent is incompressible and obeys creeping-flow Stokes equations.
4. The sphere is force-free after including both fluid/solution traction and the equal-and-opposite solute-interaction reaction.
5. The only far-field disturbance is the imposed concentration gradient; the distant solvent has zero velocity and no imposed mechanical pressure gradient.
6. The response is linear in \(G\). The condition \(a,w\ll c_0/|G|\) makes the concentration positive and justifies dropping \(O(G^2)\) terms.

The diffusivity does not enter the final result: in the zero-flux steady state it is a common prefactor in the solute flux and cancels.

## 2. Solute field

The rapid-diffusion flux is

\[
 \boldsymbol J=-D(\nabla c+c\nabla U),
 \qquad \nabla\!\cdot\boldsymbol J=0,
\]

with no normal flux at the solid surface,

\[
 (\partial_r c+c\,U')_{r=a}=0.
\]

Introduce the integrating-factor field

\[
 \phi=e^U c,
 \qquad c=e^{-U}\phi.
\]

Then

\[
 \nabla\!\cdot(e^{-U}\nabla\phi)=0.
\]

The uniform part is \(c_0e^{-U}\), and the \(l=1\) part driven by the imposed gradient can be written

\[
 \phi(r,\theta)=c_0+G h(r)\cos\theta+O(G^2),
 \qquad
 c(r,\theta)=e^{-U(r)}[c_0+G h(r)\cos\theta]+O(G^2).
\]

Thus the no-flux condition for the \(l=1\) part becomes \(h'(a)=0\). In the interaction region, separation of variables gives

\[
 h''+\left(\frac{2}{r}-U'\right)h'-\frac{2h}{r^2}=0,
 \qquad a<r<a+w.
\]

At large \(r\), \(U=0\), so the \(l=1\) harmonic has the form

\[
 h(r)=r+\frac{B}{r^2}.
\]

Only the growing coefficient is prescribed by \(G\); \(B\) is the sphere-induced dipole. Matching to this exterior form at \(R=a+w\) is equivalently

\[
 h'(a)=0,
 \qquad R h'(R)+2h(R)=3R.
\]

For numerical convenience, with \(x=(r-a)/w\), \(r=a+wx\), and \(q=dh/dx\), this is the first-order boundary-value problem

\[
 \frac{dh}{dx}=q,
 \qquad
 \frac{dq}{dx}
 =-\left[\frac{2w}{r}+2\kappa(1-x)\right]q
   +\frac{2w^2}{r^2}h,
\]

with

\[
 q(0)=0,
 \qquad
 \frac{R}{w}q(1)+2h(1)-3R=0.
\]

The actual \(l=1\) concentration coefficient is \(e^{-U}h\), not \(h\) itself.

## 3. Creeping-flow coupling and force-free translation

Use the total solution stress, including the ideal-solute osmotic pressure,

\[
 \boldsymbol\sigma=-p\boldsymbol I
 +\mu(\nabla\boldsymbol u+\nabla\boldsymbol u^{T}),
\]

where \(p\) includes the isotropic ideal-solute contribution. The conservative solute force density is \(-c\nabla U\); hence total mixture momentum balance can be written

\[
 \nabla\!\cdot\boldsymbol\sigma=c\nabla U,
 \qquad \nabla\!\cdot\boldsymbol u=0.
\]

At the sphere,

\[
 \boldsymbol u\!\cdot\boldsymbol n=V\cos\theta,
 \qquad
 (\boldsymbol u-\boldsymbol v_s)_t
 =\frac{b}{\mu}(\boldsymbol\sigma\boldsymbol n)_t,
\]

where \(\boldsymbol n\) points from the solid into the solvent. There is no separate tangential solute-friction or surface-transport term.

Apply the Lorentz reciprocal theorem using the auxiliary Stokes solution for a unit-translating sphere with the same Navier slip length. Combining the solution-stress traction with the equal-and-opposite reaction of the radial solute interaction gives the \(l=1\) projection

\[
 \frac{V}{G}
 =\frac{2}{9\mu a\,\Lambda(b/a)}
 \int_a^{a+w}
 \frac{(r-a)^2(2r+a)}{2r}
 \,e^{-U(r)}h(r)U'(r)\,dr,
 \tag{1}
\]

where the dimensionless slip correction to the translating-sphere drag is

\[
 \Lambda(\beta)=\frac{1+2\beta}{1+3\beta},
 \qquad \beta=\frac{b}{a}.
\]

Equivalently, the drag is \(6\pi\mu a\Lambda(b/a)\). For the specified purely radial conservative interaction and no tangential solute friction, slip enters (1) only through this drag factor. The finite-range integral is enough because \(U'=0\) outside \(a+w\).

Inside the integral,

\[
 U'(r)=-\frac{2\kappa}{w}\left(1-\frac{r-a}{w}\right).
\]

The sign is therefore physical: for positive \(\kappa\), \(U'<0\) in the layer and the response has the opposite sign to \(G\); reversing the interaction reverses the leading response, up to the nonlinear dependence of \(h\) on \(\kappa\).

Define the viscosity-free kernel

\[
 K(a,w,\kappa,b)
 :=\frac{2}{9a\,\Lambda(b/a)}
 \int_a^{a+w}
 \frac{(r-a)^2(2r+a)}{2r}
 \,e^{-U(r)}h(r)U'(r)\,dr.
\]

Then the prediction used for every experiment is simply

\[
 y(a,w,\kappa,b;\mu)=\frac{K(a,w,\kappa,b)}{\mu}.
 \tag{2}
\]

This explains why \(c_0\) and \(D\) are absent: \(c_0\) contributes only the isotropic equilibrium field at this order, and \(D\) cancels from the steady zero-flux equation. If \(\kappa=0\), \(U'=0\) and \(K=0\), so the response is exactly zero.

## 4. Calibration fit

For calibration record \(i\), let \(K_i\) be the kernel from (1) for its input, \(y_i\) its measured value, and \(\sigma_i=3\times10^{-5}\). The independent Gaussian likelihood gives the weighted least-squares problem

\[
 \widehat\mu
 =\arg\min_{\mu\in[0.8,1.6]}
 \sum_i\frac{(K_i/\mu-y_i)^2}{\sigma_i^2}.
\]

It is linear in \(q=1/\mu\). Before enforcing the allowed interval,

\[
 \widehat q
 =\frac{\sum_i K_i y_i/\sigma_i^2}
              {\sum_i K_i^2/\sigma_i^2},
 \qquad
 \widehat\mu=1/\widehat q,
\]

with \(q\) constrained to \([1/1.6,1/0.8]\) if necessary. Evaluating the 144 supplied records with the above kernel gives

\[
 \widehat\mu=1.1999993693\ldots,
 \qquad
 \frac{1}{144}\sum_i
 \left(\frac{K_i/\widehat\mu-y_i}{3\times10^{-5}}\right)^2
 =0.85856\ldots.
\]

The fitted value is interior to the allowed interval, and the calibration residual level is consistent with the stated Gaussian measurement uncertainty.
