# Derivation of the ring-current prediction

## 1. Microscopic process and tilted generator

Let η be a binary configuration on the ring, with exactly \(N=L/2\)
particles. Write

\[
 p_L=D e^{E/L}, \qquad q_L=D e^{-E/L}
\]

for the right- and left-jump rates. A right jump contributes \(+1\) to
\(J_+-J_-\), and a left jump contributes \(-1\). The observable uses the
per-site counting field

\[
 s_L=\frac{\lambda}{L}, \qquad
 e^{\lambda Q_t}=e^{s_L(J_+(t)-J_-(t))}.
\]

For a jump from η to η' with signed increment \(g=+1\) (right) or
\(g=-1\) (left), the tilted generator has off-diagonal entry

\[
 \mathcal L_{s_L}(\eta',\eta)=W(\eta\to\eta')e^{s_L g},
\]

while its diagonal remains the *physical* escape rate

\[
 \mathcal L_{s_L}(\eta,\eta)=-\sum_{\eta'\ne\eta}W(\eta\to\eta').
\]

Thus the counting field changes the weights in the moment generating
function, not the dynamics. For each fixed finite \(L\), the long-time
logarithmic moment-generating rate is the dominant eigenvalue
\(\alpha_L(E,\lambda;D)\) of this tilted operator. The order of limits in the
question is therefore

\[
 \psi(E,\lambda;D)=\lim_{L\to\infty}L\,\alpha_L(E,\lambda;D),
\]

with the long-time eigenvalue taken before the \(L\to\infty\) limit.

The uniform fixed-\(N\) initial distribution does not alter this dominant
eigenvalue. It only affects a finite-time prefactor, which disappears after
division by \(t\).

## 2. Homogeneous half-filled leading saddle

The field is scaled as \(E/L\), so this is the weak-asymmetry regime. For a
homogeneous density ρ, the leading extensive contribution of the stationary
current saddle to the tilted eigenvalue is

\[
 \alpha_L
 =L\rho(1-\rho)\left[
 p_L\left(e^{\lambda/L}-1\right)
 +q_L\left(e^{-\lambda/L}-1\right)
 \right]+o(L^{-1}).
\]

The factor \(\rho(1-\rho)\) is the exclusion probability for an oriented
particle-hole pair. The ring has no reservoirs, and the conserved density is
fixed at

\[
 \rho=\frac{N}{L}=\frac12,
 \qquad \rho(1-\rho)=\frac14.
\]

The expression in square brackets must be expanded relative to its value at
\(\lambda=0\); this ensures that the SCGF is zero at zero counting field:

\[
\begin{aligned}
 &p_L(e^{\lambda/L}-1)+q_L(e^{-\lambda/L}-1)\\
 &=D\left[
 e^{(E+\lambda)/L}-e^{E/L}
 +e^{-(E+\lambda)/L}-e^{-E/L}
 \right]\\
 &=\frac{D}{L^2}\left(2E\lambda+\lambda^2\right)+o(L^{-2}).
\end{aligned}
\]

Consequently,

\[
 \alpha_L(E,\lambda;D)
 =\frac{D}{4L}\left(\lambda^2+2E\lambda\right)+o(L^{-1}),
\]

and the requested leading asymptotic prediction is

\[
 \boxed{\displaystyle
 \psi(E,\lambda;D)=\frac{D}{4}\lambda(\lambda+2E).}
\]

This is in inverse microscopic time units because \(D\) is the only rate
prefactor and the clock is not rescaled between experiments.

## 3. Checks on the formula

- \(\psi(E,0;D)=0\), as required for any normalized moment generating
  function.
- The mean scaled current follows from the first derivative:
  \[
  \partial_\lambda\psi(E,0;D)=\frac{DE}{2}.
  \]
  Before the outer multiplication by \(L\), the physical current of \(Q_t\)
  is therefore \(DE/(2L)+o(L^{-1})\), consistent with
  \(p_L-q_L\sim 2DE/L\) and the half-filled pair probability \(1/4\).
- At zero field,
  \(\psi(0,\lambda;D)=D\lambda^2/4\), the symmetric-current Gaussian
  branch.
- The fluctuation-symmetry center is at \(\lambda=-E\):
  \[
  \psi(E,\lambda;D)=\psi(E,-2E-\lambda;D).
  \]
  The stated public interval
  \([ -2E-2,\,2 ]\) is invariant under this transformation.

The derivation assumes the translation-invariant (additivity-principle)
leading saddle appropriate to the requested asymptotic prediction and the
specified public domain. It neglects finite-\(L\) corrections, boundary
effects (there are no boundaries or reservoirs), and any subleading
nonuniform dynamical phase corrections. It also assumes \(E\) and λ remain
fixed as \(L\to\infty\), which is essential to the expansion above.

## 4. Calibration equation for \(D\)

For record \(i\), define

\[
 x_i=\frac{\lambda_i(\lambda_i+2E_i)}{4},
 \qquad y_i=\text{value}_i,
 \qquad \sigma_i=\text{sigma}_i.
\]

The model is \(y_i=D x_i+\epsilon_i\), with independent
\(\epsilon_i\sim\mathcal N(0,\sigma_i^2)\). The unconstrained weighted
least-squares estimate is

\[
 \widehat D_{\mathrm{WLS}}
 =\frac{\sum_i x_i y_i/\sigma_i^2}
        {\sum_i x_i^2/\sigma_i^2}.
\]

It should be constrained to the documented physical interval by

\[
 \widehat D=\min(1.2,\max(0.8,\widehat D_{\mathrm{WLS}})).
\]

Reading all 192 calibration records gives

\[
 \widehat D_{\mathrm{WLS}}=0.9370167715770512.
\]

Using this value, the calibration residual sum of squares in units of the
reported variances is \(182.3541\), or reduced
\(\chi^2=0.9547\) with one fitted parameter. This supports the linear-in-
\(D\), quadratic-in-counting-field expression above.

## 5. Prediction assumptions and edge cases

The prediction uses raw values of \(\psi\), without clipping or
normalization. It is linear in the fitted diffusivity and finite throughout
the documented input domain. An empty prediction list corresponds to an
empty NumPy result; it has no bearing on the derivation or fit.
