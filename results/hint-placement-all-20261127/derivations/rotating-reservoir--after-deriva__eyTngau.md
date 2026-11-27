# Governing equations and prediction derivation

This note derives the stationary calorimeter readouts from the apparatus description. It does not prescribe an implementation. The unknown common rotor drag is denoted by `gamma` below; the documented name `drag` is the same parameter.

## 1. State, parameters, and un-tilted dynamics

Use the state

\[
 x=(\theta,v,g,s),\qquad \theta\pmod {2\pi},\quad s\in\{-1,+1\},
\]

and abbreviate

\[
 R=3.6,\quad \gamma=\text{drag},\quad \lambda=\text{relaxation\_rate},\quad
 \kappa=\text{flip\_rate},\quad \Omega=\text{angular\_speed},
\]
\[
 T_a=\text{temperature\_a},\quad T_b=\text{temperature\_b},\quad
 \eta=\text{flux\_fraction},\quad u_s=s\Omega.
\]

The retained gas is part of the state; it is not redrawn after a collision. The collision hazard and the collision map are

\[
 r(v,g)=R\left[(1-\eta)+\eta |v-g|\right],
 \qquad S(v,g)=(g,v),
\]

where the stated reference speed is one. For a smooth periodic test function \(f\), the backward generator is

\[
\begin{aligned}
 \mathcal L f={}&v\,\partial_\theta f-gamma v\,\partial_v f
       +\gamma T_a\,\partial_{vv}f\\
 &-\lambda(g-u_s)\,\partial_g f+lambda T_b\,\partial_{gg}f\\
 &+\kappa\,[f(\theta,v,g,-s)-f(\theta,v,g,s)]\\
 &+r(v,g)\,[f(\theta,g,v,s)-f(\theta,v,g,s)].
\end{aligned}
\]

The last two lines are respectively motor flips and elastic velocity exchanges. Neither line has a heat mark. The collision map preserves \(v+g\) and \(v^2+g^2\), but it can transfer kinetic energy between the rotor and the retained gas. That transferred energy remains in the state and is not assigned directly to reservoir B.

Let \(\pi\) be the normalized stationary distribution of this generator, so that \(\pi\mathcal L=0\). Expectations below use this stationary distribution. The OU terms and the stated finite parameter ranges give finite moments; the collision rate has only linear growth in the relative speed.

## 2. Heat as an additive functional

Let

\[
 \sigma_B=\sqrt{2\lambda T_b},\qquad z=g-u_s.
\]

The physical bath-B heat increment is

\[
 dQ=a(x)\,dt+b(x)\,dW_B,
 \qquad
 a=\lambda(z^2-T_b),\quad b=-\sigma_B z.
\]

This is the Ito form of the specified Stratonovich measurement. The same \(W_B\) appears in the gas SDE, which is essential for the cross term below. In particular, for a test function, the cross coefficient is

\[
 b\sigma_B=-2\lambda T_b z.
\]

There is no contribution to \(dQ\) at a collision or a motor switch. The motor's flow-maintaining work is also not part of the calorimeter signal.

For the optional detector, put

\[
 w(\theta)=1+\varepsilon\cos(h\theta),
 \quad \varepsilon=\text{detector\_contrast},
 \quad h=\text{detector\_harmonic}.
\]

Then \(Y\) has coefficients

\[
 a_Y=w a,\qquad b_Y=w b.
\]

Because \(d\theta=v\,dt\) has finite variation, \([\theta,W_B]=0\); multiplying by \(w(\theta)\) introduces no additional Ito correction. The gain multiplies both the drift and the Wiener part of the heat signal.

## 3. Tilted generator and cumulant rates

For either signal \(Z=Q\) or \(Z=Y\), define \(a_Z,b_Z\) as above and let

\[
 \mathcal B_Z f=a_Z f+b_Z\sigma_B\,\partial_g f,
 \qquad
 \mathcal D_Z f=b_Z^2 f.
\]

The derivative term in \(\mathcal B_Z\) is the shared-noise correction. For the ungated signal specifically,

\[
 \mathcal B_Q f=\lambda(z^2-T_b)f-2\lambda T_b z\,\partial_g f,
 \qquad
 \mathcal D_Q f=2\lambda T_b z^2 f.
\]

The Feynman--Kac generator for the exponential moment \(\mathbb E[e^{kZ_t}f(x_t)]\) is

\[
 \mathcal L_k=\mathcal L+k\mathcal B_Z+\frac{k^2}{2}\mathcal D_Z.
\]

There are no terms linear or quadratic in \(k\) from collision or motor events because the signal has no jump at either event. Let \(\psi_Z(k)\) be the principal eigenvalue of \(\mathcal L_k\), equivalently

\[
 \psi_Z(k)=\lim_{t\to\infty}\frac1t\log \mathbb E_\pi[e^{kZ_t}].
\]

The requested outputs are

\[
 \text{mean}=\psi_Z'(0),\qquad
 \text{noise}=\psi_Z''(0),\qquad
 \text{third\_cumulant}=\psi_Z'''(0).
\]

Thus the third output is a signed third cumulant rate, not a skewness or a quantity normalized by the variance.

### Poisson-equation form

This gives a practical derivation without simulating long records. Let \(1\) denote the constant function, let \(\langle\cdot\rangle_\pi\) denote stationary expectation, and choose response functions \(r_1,r_2\) with zero stationary mean. Write

\[
 \mu=\psi_Z'(0),\qquad c_2=\psi_Z''(0).
\]

Since \(\mathcal B_Z1=a_Z\), the first response satisfies

\[
 \mathcal L r_1=\mu-a_Z,
 \qquad \langle r_1\rangle_\pi=0,
\]

and the mean is simply

\[
 \boxed{\mu=\langle a_Z\rangle_\pi}.
\]

The variance-rate equation and result are

\[
 \mathcal L r_2=c_2,1+2\mu r_1-2\mathcal B_Zr_1-\mathcal D_Z1,
 \qquad \langle r_2\rangle_\pi=0,
\]
\[
 \boxed{c_2=\left\langle 2\mathcal B_Zr_1+\mathcal D_Z1\right\rangle_\pi}.
\]

The \(\mathcal D_Z\) term is the instantaneous Wiener or shot contribution. The \(\mathcal B_Zr_1\) term contains all temporal correlations, including the correlation caused by using the same \(W_B\) in the gas and in the heat signal.

The third-cumulant rate is

\[
 \boxed{\psi_Z'''(0)=
 3\left\langle \mathcal B_Zr_2+\mathcal D_Zr_1\right\rangle_\pi}.
\]

These equations include rotor OU noise, gas OU noise, motor switching, collision randomness, retained-contact memory, and all their stationary correlations through \(\mathcal L\) and \(\pi\).

## 4. Calibration reduction and drag fit

The calibration data have

\[
 \eta=0,\qquad \Omega=0,\qquad \lambda=1.3,
\]

and use only the mean readout. In this case the collision rate is the constant \(R\), the motor label has no effect on either velocity equation, and the stationary means of \(v\) and \(g\) are zero. Write

\[
 V=\langle v^2\rangle,\qquad G=\langle g^2\rangle,
 \qquad C=\langle vg\rangle.
\]

The second-moment balance equations are

\[
\begin{aligned}
 0&=-2\gamma V+2\gamma T_a+R(G-V),\\
 0&=-2\lambda G+2\lambda T_b+R(V-G),\\
 0&=-(\gamma+\lambda)C.
\end{aligned}
\]

Therefore \(C=0\), and with

\[
 D=2\gamma\lambda+R(\gamma+\lambda),
\]

the bath-B mean heat rate is

\[
 \mu=\lambda(G-T_b)
 =\frac{\gamma\lambda R}{2\gamma\lambda+R(\gamma+\lambda)}(T_a-T_b).
\]

Define the conductance

\[
 K(\gamma)=\frac{\gamma\lambda R}{2\gamma\lambda+R(\gamma+\lambda)}.
\]

The calibration supplies noisy observations \(y_i\) with independent stated standard errors \(\sigma_i\), so the weighted-through-origin estimate is

\[
 \widehat K=
 \frac{\sum_i (T_{a,i}-T_{b,i})y_i/\sigma_i^2}
      {\sum_i (T_{a,i}-T_{b,i})^2/\sigma_i^2}.
\]

Inverting the conductance gives

\[
 \widehat\gamma=
 \frac{\widehat K\lambda R}
 {\lambda R-\widehat K(2\lambda+R)},
\]

with the physical constraint \(0.4\leq\gamma\leq1.1\) applied if the noisy estimate falls outside the allowed interval.

The supplied calibration file contains 288 records, all with \(\sigma=0.001\), but only 12 unique input settings (the unique settings are repeated). Directly applying the formula to all records gives approximately

\[
 \widehat K=0.35493393,
 \qquad \widehat\gamma=0.66995416.
\]

The three flip rates do not enter this calibration mean, which is a useful consistency check on the reduction.

## 5. Angularly gated preparation

For the exact gated process, retain \(\theta\) in the generator through \(v\partial_\theta\), use \(a_Y=wa\), \(b_Y=wb\), and solve the same tilted-generator problem on the circle. The specified initial phase is uniform and independent of the stationary \((v,g,s)\) ensemble. The corresponding stationary product phase measure is uniform, although the phase has temporal correlations with the velocity history through \(\dot\theta=v\).

The Fourier coefficients needed for an exact phase calculation are

\[
 w_0=1,\qquad w_{\pm h}=\frac{\varepsilon}{2},
\]

and

\[
 (w^2)_0=1+\frac{\varepsilon^2}{2},\quad
 (w^2)_{\pm h}=\varepsilon,\quad
 (w^2)_{\pm2h}=\frac{\varepsilon^2}{4}.
\]

The documented gated predictor instead uses the limiting approximation that the detector phase is independently and rapidly mixed. Under that approximation, phase averages enter the tilted operator as

\[
 \langle w\rangle_\theta=1,qquad
 m_2=\langle w^2\rangle_\theta=1+\frac{\varepsilon^2}{2}.
\]

Consequently the effective tilted generator for the approximation is

\[
 \mathcal L_k^{\rm mix}
 =\mathcal L+k\mathcal B_Q+\frac{k^2}{2}m_2\mathcal D_Q.
\]

The mean is unchanged from the ungated signal. The correlation part generated by \(\mathcal B_Q\) is unchanged, while the direct Wiener contribution is multiplied by \(m_2\); the same \(m_2\) multiplies the \(\mathcal D_Qr_1\) term in the third-cumulant rate. In this independent-phase limit the harmonic number \(h\) does not affect the result; it would matter for a finite phase-mixing calculation. Zero contrast gives the original ungated readouts exactly.

The gated preparation is restricted to \(\Omega=0\) when \(\varepsilon\ne0\), as documented. All other dynamics, including the finite retained-contact relaxation and state-dependent collision hazard, remain unchanged.

## 6. Assumptions used by the predictions

1. The drag is one common constant \(\gamma\) for every experiment and is inferred only from the calibration means.
2. Records are stationary, so transient preparation terms do not contribute to long-time cumulant rates.
3. The retained gas velocity is persistent across collisions; a collision only swaps \(v\) and \(g\).
4. Collision and motor events have no heat marks, and their randomness affects heat only through the evolving state and its correlations.
5. The heat's Wiener term shares \(W_B\) with the gas OU equation; dropping that shared-noise derivative would give incorrect noise and third-cumulant rates.
6. The requested `noise` is a centered variance rate and the requested `third_cumulant` is the centered third cumulant rate.
7. For nonzero detector contrast, the supplied approximation replaces the exact angle-history problem by independently rapid phase mixing, with the phase moments above and no detector back-action or added noise.
