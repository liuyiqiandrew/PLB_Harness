# Derivation of the reported heat-fluctuation rate

## 1. Notation and model

Write

\[
k=\text{stiffness},\qquad r=\text{drive\_ratio},\qquad \mu=\text{mobility},
\]

and retain \(T\) temporarily before setting \(T=1\). Define

\[
H=k(-I+rR),\qquad R=\begin{pmatrix}0&1\\-1&0\end{pmatrix}.
\]

The position process is the two-dimensional Ornstein--Uhlenbeck process

\[
dX=\mu H X\,dt+\sqrt{2D}\,dW,
\qquad D=\mu T.
\]

The heat into the bath specified by the apparatus is the Stratonovich line
integral

\[
Q_t=\int_0^t h(X_s)\circ dX_s,
\qquad h(x)=Hx.
\]

There is no additional kinetic-energy term: this line integral is the entire
observable.

The matrix identities used below are

\[
R^T=-R,\quad R^2=-I,\quad H^TH=k^2(1+r^2)I,\quad
\operatorname{tr}H=-2k.
\]

## 2. Stationary state and mean heat rate

The stationary covariance is isotropic:

\[
\Sigma=\frac{T}{k}I.
\]

Indeed, it solves the Lyapunov equation

\[
(\mu H)\Sigma+\Sigma(\mu H)^T+2D I=0.
\]

The stationary density is therefore

\[
\rho_{\rm ss}(x)\propto
\exp\left(-\frac{k|x|^2}{2T}\right),
\]

but its probability current is nonzero:

\[
j_{\rm ss}(x)=\mu k r R x\,\rho_{\rm ss}(x).
\]

This current is why the circulating force contributes a positive mean heat
rate even though the stationary density is the equilibrium-looking Gaussian.

Converting the Stratonovich integral to Ito form gives

\[
dQ_t=h(X_t)\cdot dX_t+D\,\operatorname{div}h\,dt.
\]

Since \(\operatorname{div}h=-2k\), its stationary mean rate is

\[
\begin{aligned}
\bar q
&=\mathbb E_{\rm ss}[h(X)\cdot(\mu h(X))]
  +D\operatorname{div}h\\
&=\mu k^2(1+r^2)\mathbb E_{\rm ss}|X|^2-2\mu kT\\
&=2\mu kT r^2.
\end{aligned}
\]

Thus, in the fixed apparatus units,

\[
\boxed{\bar q=2\mu k r^2>0.}
\]

The relative heat in the input is \(z=Q_t/(\bar q t)\), not an
unnormalized heat rate.

## 3. Tilted generator for the heat

For

\[
\Psi(s)=\lim_{t\to\infty}\frac1t\log
\mathbb E\left[e^{sQ_t}\right],
\]

the tilted generator associated with the Stratonovich integral is

\[
\mathcal L_s f
=D\Delta f+(\mu Hx+2DsHx)\cdot\nabla f
 +\left[s\,h\cdot(\mu Hx)+sD\operatorname{div}h
 +Ds^2|h|^2\right]f.
\]

Use a Gaussian right eigenfunction

\[
\phi_s(x)=\exp\left(-\frac{\alpha |x|^2}{2}\right).
\]

The coefficient of \(|x|^2\) in
\(\mathcal L_s\phi_s/\phi_s\) vanishes if

\[
D\alpha^2+\mu k\alpha+2Dsk\alpha
 +s\mu k^2(1+r^2)+Ds^2k^2(1+r^2)=0.
\]

Introduce dimensionless variables

\[
v=Ts,\qquad a=\frac{T\alpha}{k}.
\]

The root continuously connected to the stationary eigenfunction at \(s=0\)
is

\[
a=\frac{-1-2v+\sqrt{1-4r^2v(1+v)}}{2}.
\]

The corresponding eigenvalue is the scaled cumulant generating function:

\[
\boxed{
\Psi(s)=\mu k\left[1-\sqrt{1-4r^2Ts(1+Ts)}\right].
}
\]

The square-root branch is chosen so that \(\Psi(0)=0\). Its symmetry under
\(Ts\mapsto-1-Ts\) is the heat fluctuation symmetry. The SCGF is finite on
the interval where the radicand is nonnegative; the endpoint slopes cover
all finite heat-rate values, so its Legendre transform gives the rate
function for the requested \(z\)-domain.

Differentiating at zero recovers

\[
\Psi'(0)=2\mu kT r^2=\bar q,
\]

as required by the stationary calculation.

## 4. Legendre transform and prediction formula

For an unnormalized heat rate \(u=Q_t/t\), the rate function is

\[
J(u)=\sup_s\{su-\Psi(s)\}.
\]

Set

\[
q=\frac{u}{\mu kT}.
\]

Evaluating the supremum gives

\[
J(u)=\mu k\left[
\sqrt{\frac{(1+r^2)(q^2+4r^2)}{4r^2}}
 -\frac q2-1\right].
\]

For the reported relative heat, \(u=\bar q z=2\mu kT r^2z\), hence

\[
q=2r^2z
\]

and the requested inverse-time rate is

\[
\boxed{
I(z)=\mu k\left[
\sqrt{(1+r^2)(1+r^2z^2)}-r^2z-1
\right].
}
\]

With \(T=1\), this is the full prediction over the stated input domain. It
is finite for every real \(z\), nonnegative, and satisfies \(I(1)=0\). The
dependence on the unknown mobility is only the overall factor \(\mu\),
because the experiment normalizes by that preparation's own \(\bar q\).

Equivalently, the mobility-free response factor for one input is

\[
g(k,r,z)=k\left[
\sqrt{(1+r^2)(1+r^2z^2)}-r^2z-1
\right],
\qquad I(z)=\mu g(k,r,z).
\]

## 5. Common-mobility calibration

For calibration record \(i\), let \(y_i\) be its measured value, \(\sigma_i\)
its supplied standard deviation, and \(g_i\) the response factor above. The
independent Gaussian model is

\[
y_i=\mu g_i+\varepsilon_i,
\qquad \varepsilon_i\sim N(0,\sigma_i^2).
\]

The unconstrained weighted maximum-likelihood estimate is

\[
\hat\mu
=\frac{\sum_i g_i y_i/\sigma_i^2}
        {\sum_i g_i^2/\sigma_i^2}.
\]

If this estimate left the apparatus interval, the constrained estimate would
be projected onto \([0.8,1.3]\). Applying the formula to all 256 calibration
records gives

\[
\boxed{\hat\mu=1.0799612406,}
\]

already inside the allowed interval. The resulting calibration residual mean
square in units of the supplied \(\sigma_i\) is approximately \(0.9464\),
consistent with the stated independent Gaussian reading noise.

## 6. Assumptions used

1. The SDE is interpreted with the usual Ito dynamics; only the heat line
   integral is Stratonovich, as specified.
2. \(k\), \(r\), and \(\mu\) are constant during each observation, with one
   common isotropic \(\mu\) across all calibration and prediction inputs.
3. Each trajectory starts from the stationary Gaussian state for its own
   preparation, including the circulating stationary current.
4. There is no endpoint position conditioning. Consequently, any endpoint
   contribution generated by algebraic rewrites is sublinear in \(t\) and does
   not alter the inverse-time large-deviation rate.
5. The limits defining \(I\) are taken before any numerical approximation:
   there is no finite-time, finite-bin, or inertial correction.
6. \(T=1\) and Boltzmann's constant is one in the supplied apparatus units;
   the displayed \(T\)-dependent equations only make the scaling transparent.
