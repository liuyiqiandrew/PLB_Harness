# Derivation of the reported heat-fluctuation rate

## 1. Notation and model

Write

\[
 k=\texttt{stiffness},\qquad a=\texttt{drive\_ratio},\qquad
 \mu=\text{mobility},\qquad T=1,
\]

and let \(R^T=-R\), \(R^2=-I\). Define

\[
 f(x)=k(-I+aR)x,\qquad b(x)=\mu f(x).
\]

The position process is therefore

\[
 dX=b(X)\,dt+\sqrt{2\mu T}\,dW.
\]

The heat in the statement is the Stratonovich functional

\[
 Q_t=\int_0^t f(X_s)\mathbin{\circ}dX_s.
\]

The mobility is the only unknown and is common to all preparations.

## 2. Stationary state and mean heat rate

The drift matrix is \(A=\mu k(-I+aR)\). The stationary covariance \(C\)
satisfies the Lyapunov equation

\[
 AC+CA^T+2\mu T I=0.
\]

Since the coefficients are isotropic apart from the antisymmetric rotation,

\[
 C=\frac{T}{k}I.
\]

Thus the stationary density is the equilibrium-looking Gaussian

\[
 p_{\rm st}(x)=\frac{k}{2\pi T}
 \exp\left(-\frac{k|x|^2}{2T}\right),
\]

but it has a nonzero circulating current. Specifically,

\[
 J_{\rm st}(x)=\mu k a R x\,p_{\rm st}(x).
\]

The conservative part of the heat is a boundary term:

\[
 \int_0^t (-kX_s)\mathbin{\circ}dX_s
 =-\bigl(U(X_t)-U(X_0)\bigr).
\]

The stationary mean rate is consequently supplied by the rotational part:

\[
\begin{aligned}
 \bar q
 &=\mathbb E_{\rm st}\left[(kaRX)\cdot b(X)\right]\\
 &=\mu k^2a^2\,\mathbb E_{\rm st}|X|^2
 =2\mu kTa^2.
\end{aligned}
\]

With \(T=1\), the normalization in the measurement is

\[
 q_{\rm bar}=2\mu k a^2.
\]

## 3. SCGF of the heat

For the Stratonovich-to-Itô conversion, use

\[
 Q_t=\int_0^t f(X_s)\cdot dX_s
      +\mu T\int_0^t \nabla\cdot f(X_s)\,ds,
\]

where \(\nabla\cdot f=-2k\). Since \(b=\mu f\), the additive functional has

\[
 dQ_t=\left[\mu|f(X_t)|^2-2\mu Tk\right]dt
       +\sqrt{2\mu T}\,f(X_t)\cdot dW_t.
\]

Let
\[
 \psi(\lambda)=\lim_{t\to\infty}t^{-1}
 \log\mathbb E[e^{\lambda Q_t}].
\]
The tilted backward generator is

\[
 \mathcal L_\lambda
 =\mu T\Delta
  +\left[b+2\lambda\mu T f\right]\cdot\nabla
  +\lambda\left(f\cdot b+\mu T\nabla\cdot f\right)
  +\lambda^2\mu T|f|^2.
\]

Use the Gaussian eigenfunction

\[
 \phi_c(x)=\exp\left(-\frac{c|x|^2}{2}\right).
\]

Because \(x^TRx=0\), \(f\cdot\nabla\phi_c=ck|x|^2\phi_c\),

\[
 \Delta\phi_c=(c^2|x|^2-2c)\phi_c,
 \qquad |f|^2=k^2(1+a^2)|x|^2.
\]

Cancellation of the \(|x|^2\) term gives the root continuous from \(c=0\)
at \(\lambda=0\):

\[
 Tc^2+k(1+2T\lambda)c
 +k^2\lambda(1+T\lambda)(1+a^2)=0,
\]

\[
 c=\frac{k}{2T}\left[-(1+2T\lambda)
 +\sqrt{1-4a^2T\lambda(1+T\lambda)}\right].
\]

The principal eigenvalue is therefore

\[
 \boxed{\psi(\lambda)=\mu k
 \left[1-\sqrt{1-4a^2T\lambda(1+T\lambda)}\right]}.
\]

It has \(\psi'(0)=2\mu kTa^2=\bar q\), as required. The square-root
domain is the SCGF domain; the long-time rate uses the corresponding
Legendre-Fenchel transform. No finite-time, endpoint, or finite-bin
correction is included.

## 4. Rate function for the reported relative heat

Let \(z=q/\bar q\), and set \(s=T\lambda\). Then

\[
 \frac{I(z)}{\mu k}
 =\sup_s\left\{
 2a^2zs-1+\sqrt{1-4a^2s(1+s)}
 \right\}.
\]

Writing \(w=2s+1\), the stationary point obeys

\[
 w=\frac{z\sqrt{1+a^2}}{\sqrt{1+a^2z^2}}.
\]

Substitution gives the closed form

\[
 \boxed{
 I(z;k,a,\mu)=\mu k\left[
 \sqrt{(1+a^2)(1+a^2z^2)}-a^2z-1
 \right].
 }
\]

Equivalently, if

\[
 g(a,z)=\sqrt{(1+a^2)(1+a^2z^2)}-a^2z-1,
\]

the response is \(I=\mu k g(a,z)\). This gives \(I(1)=0\), is nonnegative
on the stated domain, and uses the preparation's own mean heat rate in the
definition of \(z\). In particular, the normalized shape \(g\) is independent
of mobility; mobility only multiplies the inverse-time rate.

## 5. Mobility fit from calibration

For calibration record \(i\), calculate

\[
 h_i=k_i g(a_i,z_i).
\]

The independent Gaussian likelihood with known \(\sigma_i\) is minimized by
the weighted least-squares estimate

\[
 \hat\mu_{\rm unconstrained}
 =\frac{\sum_i h_i y_i/\sigma_i^2}
        {\sum_i h_i^2/\sigma_i^2},
\]

then constrained to the physical interval:

\[
 \hat\mu=\min(1.3,\max(0.8,\hat\mu_{\rm unconstrained})).
\]

Using all 256 supplied records gives

\[
 \hat\mu=1.0799612406033186,
\]

which is already within \([0.8,1.3]\). The supplied standard deviations are
all \(0.0004\), so this is also ordinary least squares up to a common weight.

## Assumptions used

1. The process is the stated overdamped linear diffusion; there is no
   additional inertial kinetic-energy term.
2. Each observation starts from the stationary Gaussian with its circulating
   probability current, and neither endpoint is fixed or conditioned.
3. The Stratonovich line integral is converted with the full diffusion
   correction before forming the tilted generator.
4. The long-time limits in the definition of \(I\) are taken exactly; endpoint
   boundary terms do not contribute to the reported inverse-time rate.
5. \(T=1\) and \(k_B=1\) in apparatus units, and one common constant mobility
   applies across all calibration and prediction inputs.
