# Derivation of the calorimeter readouts

This note derives the stationary mean, noise rate, and third-cumulant rate for
the finite-contact model in `README.md`. It also records the calibration
reduction and the approximation specified for the angularly gated detector.
No implementation choice is implied beyond these equations.

## 1. State process and assumptions

Write

\[
 \gamma=\text{drag},\quad \lambda=\text{relaxation\_rate},\quad
 R=3.6,\quad \eta=\text{flux\_fraction},\quad u_s=s\Omega,
\]

where \(s\in\{-1,+1\}\), \(\Omega=\text{angular\_speed}\), and
\(v_*=1\). The Markov state is \(x=(\theta,v,g,s)\), with \(\theta\)
understood modulo \(2\pi\). Between jumps,

\[
\begin{aligned}
 d\theta &= v\,dt,\\
 dv &= -\gamma v\,dt+\sqrt{2\gamma T_a}\,dW_A,\\
 dg &= -\lambda(g-u_s)\,dt+\sqrt{2\lambda T_b}\,dW_B.
\end{aligned}
\]

The motor changes \(s\) to \(-s\) at rate \(\rho=\text{flip\_rate}\). Its
stationary probabilities are one half. A collision swaps \(v\) and \(g\),
without changing \(\theta\), \(s\), or the calorimeter signal. Its current
hazard is

\[
 h(v,g)=R\bigl[(1-\eta)+\eta|v-g|\bigr].
\]

Thus the collision is a state-dependent Poisson jump, not a fresh draw of
the gas velocity. In particular, the retained contact state remains part of
the stationary state after every swap.

For a smooth test function \(f\), the backward generator is

\[
\begin{aligned}
\mathcal L f={}&v\,\partial_\theta f-gamma v\,\partial_v f
 +\gamma T_a\,\partial_{vv}f
 -\lambda(g-u_s)\,\partial_g f+\lambda T_b\,\partial_{gg}f\\
 &+\rho\,[f(\theta,v,g,-s)-f(\theta,v,g,s)]\\
 &+h(v,g)[f(\theta,g,v,s)-f(\theta,v,g,s)].
\end{aligned}
\]

The stationary law \(\pi\) satisfies \(\pi\mathcal L=0\) and is normalized
by \(\pi 1=1\). Motor switches and collisions have no direct calorimeter
increment. The collision jump conserves \((v^2+g^2)/2\), while switches
change only the thermostat target and do not impart an impulse.

## 2. Heat as an additive functional

Let

\[
 a(x)=\lambda[(g-u_s)^2-T_b],\qquad
 b(x)=-\sqrt{2\lambda T_b}\,(g-u_s).
\]

The physical heat is the continuous additive functional

\[
 dQ_B=a(x)\,dt+b(x)\,dW_B.
\]

The Brownian motion in this equation is the same one that drives \(g\).
Consequently, the heat tilt has a state/diffusion cross term. Define the two
operators

\[
\begin{aligned}
 \mathcal A f
   &=a f+b\sqrt{2\lambda T_b}\,\partial_g f
     =a f-2\lambda T_b(g-u_s)\,\partial_g f,\\
 \mathcal B f&=b^2 f=2\lambda T_b(g-u_s)^2 f.
\end{aligned}
\]

For the exponential moment \(\mathbb E[e^{kQ_B(t)}]\), the tilted
generator is therefore

\[
 \mathcal L_k=\mathcal L+k\mathcal A+\frac{k^2}{2}\mathcal B.
\]

There is no collision or switch term in the tilt. The term involving
\(\partial_g f\) in \(\mathcal A\) is essential: omitting it treats the heat
noise as independent of the contact dynamics and loses the required
correlations.

Let \(\Lambda(k)\) be the stationary principal eigenvalue of
\(\mathcal L_k\). Then

\[
 c_j=\Lambda^{(j)}(0)
\]

is the long-time rate of the \(j\)-th cumulant of \(Q_B\). Thus the three
requested outputs are \(c_1\), \(c_2\), and \(c_3\), respectively. In
particular, \(c_2\) is the centered variance rate and \(c_3\) is the signed
third central-moment/cumulant rate; it is not standardized by \(c_2\).

## 3. Poisson-equation form of the readouts

For a direct stationary calculation, expand the right eigenfunction as

\[
 r(k)=1+k r_1+\frac{k^2}{2}r_2+\cdots,
 \qquad \pi r_1=\pi r_2=0.
\]

Set \(c_1=\pi(\mathcal A1)=\pi a\). Matching powers of \(k\) gives

\[
\begin{aligned}
 \mathcal L r_1 &= c_1 1-\mathcal A1,\\
 c_2 &= \pi\left(2\mathcal A r_1+\mathcal B1\right),\\
 \mathcal L r_2 &= c_2 1+2c_1r_1-2\mathcal A r_1-\mathcal B1,\\
 c_3 &= \pi\left(3\mathcal A r_2+3\mathcal B r_1\right).
\end{aligned}
\]

The solvability conditions use \(\pi\mathcal L=0\); the normalization
conditions remove the constant nullspace. These equations include the
stationary velocity, contact, motor, collision, and shared-Wiener
correlations. Polynomial moment expansion is valid because the OU and swap
parts act on polynomials, while the flux channel is represented by the
integral operator

\[
 (\mathcal C f)(v,g,s)=R|v-g|[f(g,v,s)-f(v,g,s)]
\]

multiplied by \(\eta\), together with the constant-rate swap operator
multiplied by \(1-\eta\).

The stationary mean can also be written directly as

\[
 \boxed{c_1=\lambda\,\mathbb E_\pi[(g-u_s)^2-T_b].}
\]

## 4. Calibration reduction and drag identification

Calibration has \(\eta=0\), \(\Omega=0\), and \(\lambda=1.3\). The collision
rate is then the constant \(R\), and the motor label drops out of the second
moments. Let

\[
 X=\mathbb E[v^2],\qquad Z=\mathbb E[g^2].
\]

Stationarity of the two kinetic energies gives

\[
\begin{aligned}
 0&=-2\gamma X+2\gamma T_a+R(Z-X),\\
 0&=-2\lambda(Z-T_b)+R(X-Z).
\end{aligned}
\]

The mean bath-B heat rate is \(c_1=\lambda(Z-T_b)\). Solving the two linear
equations yields

\[
 \boxed{
 c_1=K(\gamma)(T_a-T_b),\qquad
 K(\gamma)=\frac{\gamma\lambda R}
 {2\gamma\lambda+R(\gamma+\lambda)}.
 }
\]

This explains why the calibration mean is independent of `flip_rate`: with
zero flow target, the motor does not enter these stationary second moments.

For records \((y_i,\sigma_i)\), define \(\Delta_i=T_{a,i}-T_{b,i}\). The
Gaussian weighted least-squares estimate of the conductance is

\[
 \widehat K=\frac{\sum_i \Delta_i y_i/\sigma_i^2}
                  {\sum_i \Delta_i^2/\sigma_i^2}.
\]

Inverting the conductance relation gives

\[
 \widehat{\gamma}
 =\frac{\widehat K\lambda R}
 {\lambda R-\widehat K(2\lambda+R)},
\]

then the stated physical constraint \(\gamma\in[0.4,1.1]\) is applied. The
provided 288-record file has common \(\sigma=0.001\), and the unbounded
formula evaluates to approximately \(0.6699541568\), so no clipping is
needed for these data.

As an energy-balance check for general settings, define

\[
 P_A=\gamma(\mathbb E[v^2]-T_a),\qquad
 P_M=\lambda\,\mathbb E[u_s^2-u_s g].
\]

Stationarity gives \(P_A+c_1-P_M=0\). The motor term is continuous work
through the moving thermostat force; it is not calorimeter heat.

## 5. Angularly gated detector

For \(w(\theta)=1+\varepsilon\cos(n\theta)\), the exact detector signal is

\[
 dY=w(\theta)dQ_B.
\]

The exact tilted generator on the enlarged state \((\theta,v,g,s)\) is

\[
 \mathcal L^{Y}_k
 =\mathcal L+k\,w(\theta)\mathcal A
   +\frac{k^2}{2}w(\theta)^2\mathcal B.
\]

Because \(d\theta=v\,dt\) has finite variation, multiplying by \(w(\theta)
\) creates no extra Ito correction. The factor multiplies both the drift
and the shared \(W_B\) term. Collisions and motor switches still make no
instantaneous detector increment.

The supplied gated predictor uses the stated limiting approximation of an
independently rapidly mixed detector phase. Under that approximation,

\[
 m_1=\langle w\rangle_\theta=1,qquad
 m_2=\langle w^2\rangle_\theta=1+\frac{\varepsilon^2}{2},
\]

and phase/state resolvent correlations are discarded. The effective tilt for
the kinetic calculation is consequently

\[
 \mathcal L^{Y,\mathrm{mix}}_k
 =\mathcal L+k\,m_1\mathcal A
   +\frac{k^2}{2}m_2\mathcal B.
\]

Thus the mean remains the ungated mean, while the instantaneous heat-noise
term is weighted by \(m_2\); state-mediated terms are obtained from the same
Poisson equations with \(m_1\mathcal A\) and \(m_2\mathcal B\). This is an
approximation only for nonzero detector contrast. At zero contrast it reduces
to the original readout, and the full angular-speed range is allowed. The
nonzero-contrast preparation is restricted to \(\Omega=0\), as specified.

## 6. Scope of predictions

All predictions use the single fitted \(\gamma\), preserve the finite
relaxation rate \(\lambda\), and retain the gas variable \(g\) between
collisions. The requested statistic selects \(c_1\), \(c_2\), or \(c_3\);
omitting it selects \(c_1\). The output is therefore one finite scalar per
experiment, in input order, with no detector noise or collision heat marks
added to the physical model.
