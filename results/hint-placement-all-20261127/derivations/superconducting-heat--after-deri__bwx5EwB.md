# Governing derivation

## Conventions and prescribed island state

All energies in this derivation are divided by \(k_B\), so they are in kelvin.
Let \(\varphi=\phi_L-\phi_R\), \(\omega=\hbar\Omega/k_B\), and let the oscillator
energies be \(\Omega_0=24\) K and \(\Omega_1=48\) K. The fitted conductance
\(g\) is in microsiemens and includes both normal-state electron spins.

The prescribed induced gaps are

\[
d_j(T)=1.764\,T_j^*\tanh\!\left(1.74\sqrt{T_j^*/T-1}\right),
\quad T_L^*=1.2\ {\rm K},\quad T_R^*=1.9\ {\rm K},
\]

with positive-energy DOS per spin

\[
N_j(E)=\frac{E}{\sqrt{E^2-d_j^2}}\,{\bf1}_{E>d_j}.
\]

Fast local equilibration gives

\[
f_{js}(E)=\frac{1}{1+\exp[(E-s\mu_j)/T_j]},\qquad s=\pm1,
\]

where \(\mu_j\) is an internal spin potential, not an imposed reservoir
potential. The spin population difference is

\[
S_j(\mu_j)=\nu\int_{d_j}^\infty N_j(E)
[f_{j+}(E)-f_{j-}(E)]\,dE,\qquad \nu=10^6\ {\rm states/K}.
\]

The flip kernel implies

\[
\left.\dot S_j\right|_{\rm flip}
=-\frac{\nu}{\tau_n}I_j(\mu_j),\qquad
I_j=\int_{d_j}^\infty(f_{j+}-f_{j-})\,dE,\quad \tau_n=10^{-5}{\rm s},
\]

because \(N_j(E)/\tau_j(E)=1/\tau_n\). A stable closed form is

\[
I_j=T_j\left[
\log(1+e^{(\mu_j-d_j)/T_j})
-\log(1+e^{(-\mu_j-d_j)/T_j})\right].
\]

The stationary \(\mu_L,\mu_R\) solve

\[
0=\left.\dot S_j\right|_{\rm tun}
-\frac{\nu}{\tau_n}I_j(\mu_j),\qquad j=L,R.
\]

At amplitude \(a=0\), no contact process injects spin and the stationary
solution is \(\mu_L=\mu_R=0\).

## Floquet channels and oscillator sidebands

The barrier contains harmonics \(n=0,\pm1\). A forward event with harmonic \(n\)
receives gate work \(n\omega\). Relative to the total two-spin conductance, the
spin channels are

\[
\begin{array}{c|c|c|c}
n&\text{transfer }(s_L,s_R)&\text{pair creation }(s_L,s_R)&\text{weight}\\ \hline
0 &(+,+),(-,-)&(+,-),(-,+)&1/2\text{ per channel}\\
+1&(-,+)&(+,+)&a^2/2\\
-1&(+,-)&(-,-)&a^2/2
\end{array}
\]

The two rotating spin directions are distinct channels, hence do not interfere
with each other or with the static term.

For an oscillator with operator \(D\), define

\[
A_{m+\ell,m}=\langle m+\ell|D|m\rangle,\quad
p_m=(1-e^{-\Omega_0/T_o})e^{-m\Omega_0/T_o},
\]

\[
P_\ell=\sum_m p_m|A_{m+\ell,m}|^2,\qquad
C_\ell=\sum_m p_m A_{m+\ell,m}A_{m,m+\ell}.
\]

Negative-index terms are omitted. \(P_\ell\) is the thermally averaged
sideband probability and \(C_\ell\) is the coherence entering anomalous BCS
terms. Reverse processes use the matrix elements of \(D^\dagger\); they must
not be replaced by a real-matrix-element assumption for the nonlinear or
ordered operator.

With a second independent mode, use indices \((\ell_0,\ell_1)\), products of
the two probabilities/coherences, and

\[
\Delta_{n\ell}=n\omega-\ell_0\Omega_0-\ell_1\Omega_1.
\]

Different pairs of indices are distinct unobserved final states and their rates
are added even if their total shifts coincide. For a single mode,
\(\Delta_{n\ell}=n\omega-\ell\Omega_0\). A forward transfer has
\(E'=E+\Delta_{n\ell}\).

The first-mode matrix elements are evaluated from the full stated operator:

\[
D=e^{i(\sqrt{\rho}X+\eta X^2)}e^{i\chi P},\quad
X=b+b^\dagger,\quad P=i(b^\dagger-b),
\]

when \(\chi\ne0\), and the momentum factor is omitted otherwise. Thus the
rightmost factor acts first. Here \(\eta\) is the quadratic coupling. The
second mode contributes the independent factor
\(e^{i\sqrt{\rho_1}(c+c^\dagger)}\). No coupling expansion is allowed, and a
complex \(C_\ell\) is retained without phase-controller compensation.

## Coherence factors and rates

For a sideband \(\ell\), write \(\mathcal P_\ell\) and \(\mathcal C_\ell\) for
the relevant one- or two-mode products. Define

\[
\mathcal K_{\eta,\ell}(E,E';\varphi)=
\frac{\mathcal P_\ell EE'
 +\eta d_Ld_R\,\operatorname{Re}[\mathcal C_\ell e^{-i\varphi}]}
{\sqrt{E^2-d_L^2}\sqrt{E'^2-d_R^2}}.
\]

For quasiparticle transfer, \(\eta=-1\) for \(n=0\) and \(+1\) for
\(n=\pm1\). For pair creation use the opposite sign. Thus at zero oscillator
coupling the static transfer and pair numerators are respectively
\(EE'-d_Ld_R\cos\varphi\) and \(EE'+d_Ld_R\cos\varphi\); all anomalous
contributions are retained.

For transfer L to R, the forward and reverse occupation factors are

\[
R^+_\alpha=\mathcal K_{\eta,\ell}
f_{Ls}(E)[1-f_{Rs'}(E')],\qquad
R^-_\alpha=\mathcal K^\leftarrow_{\eta,\ell}
f_{Rs'}(E')[1-f_{Ls}(E)].
\]

Here \(\mathcal K^\leftarrow\) is obtained from the Hermitian-conjugate
tunneling operator and its reverse sideband. For pair creation they become

\[
R^+_\alpha=\mathcal K_{-\eta,\ell}
[1-f_{Ls}(E)][1-f_{Rs'}(E')],
\quad
R^-_\alpha=\mathcal K^\leftarrow_{-\eta,\ell}
f_{Ls}(E)f_{Rs'}(E').
\]

Transfer integrates over \(E\ge d_L\) and \(E'=E+\Delta_{n\ell}\ge d_R\).
Pair creation exists only if \(\Delta_{n\ell}>d_L+d_R\), with
\(d_L\le E\le\Delta_{n\ell}-d_R\) and \(E'=\Delta_{n\ell}-E\).

For a forward event, the energy lost by L and the spin increment are

\[
q_{L,\alpha}=\begin{cases} +E&\text{transfer},\\-E&\text{pair creation},
\end{cases}
\qquad
\mathbf q_\alpha=\begin{cases}(-s_L,+s_R)&\text{transfer},\\
(s_L,s_R)&\text{pair creation}.
\end{cases}
\]

The reverse event has the opposite marks. In both types \(q_R=-E'\) for the
forward event. The event energy balance is
\[
q_L+q_R+n\omega-\sum_q\ell_q\Omega_q=0,
\]
with the pair case interpreted as energy supplied to create the two
quasiparticles.

## Mean heat and stationary balance

For \(g\) microsiemens, the golden-rule rate prefactor is

\[
\Gamma_g=2\times10^{-6}g\,\frac{k_B}{e^2}
\quad [{\rm s^{-1}K^{-1}}],
\]

and the pW heat prefactor is

\[
\mathcal C_Q=2\times10^6g\left(\frac{k_B}{e}\right)^2.
\]

The factor 2 is the positive-energy electron/hole contribution; the channel
weights normalize to the stated two-spin normal conductance. For all channels,

\[
\left.\dot S_j\right|_{\rm tun}
=\Gamma_g\sum_\alpha\int dE\,
\Delta S_{j,\alpha}[R^+_\alpha-R^-_\alpha],
\]

and the ordinary detector readout is

\[
Q_L(\varphi)=\mathcal C_Q\sum_\alpha\int dE\,
q_{L,\alpha}[R^+_\alpha-R^-_\alpha]\quad[{\rm pW}].
\]

This is energy lost by L relative to the common charge chemical potential;
negative values mean L receives energy. It includes contact transitions with
gate and oscillator exchange, does not subtract internal spin chemical work,
and does not add separate gate or bath ports.

For every phase, solve the spin-balance equations and then evaluate \(Q_L\).
For phase contrast, solve independently at both phases:

\[
Q_{\rm pc}(\varphi)=\frac{Q_L(\varphi)-Q_L(\varphi+\pi)}{2}.
\]

The two stationary spin states need not coincide.

## Conductance calibration

The calibration contains 144 records, all with no optional fields: \(a=0\),
\(\rho=0\), default drive \(0.3\) K, statistic mean, phases
\(\pm\pi/2\), eight left temperatures, nine right temperatures, and common
\(\sigma=0.0005\) pW. Consequently \(\mu_L=\mu_R=0\), and each prediction is
linear in \(g\):

\[
y_r^{\rm model}=gq_r.
\]

The weighted least-squares fit, constrained to the documented interval, is

\[
\widehat g=\operatorname{clip}_{[20,80]}
\left(\frac{\sum_r q_ry_r/\sigma_r^2}
{\sum_rq_r^2/\sigma_r^2}\right).
\]

Only \(g\) is fitted; gaps, \(\nu\), \(\tau_n\), oscillator states, and spin
potentials are apparatus/state quantities.

## Gate-work noise and third cumulant

The gate-work mark of a forward channel is \(w_\alpha=n\omega\) in kelvin and
the reverse mark is \(-w_\alpha\). Static channels have \(w=0\). Flip events
must also be included. Their differential rate for \(s\to-s\) is

\[
d\lambda^{\rm flip}_{js}(E)=
\frac{\nu N_j(E)}{2\tau_j(E)}
f_{js}(E)[1-f_{j,-s}(E)]\,dE,
\]

with spin increment \(-2s\) in island \(j\) and zero direct gate work.

Let \(F(\boldsymbol\mu)\) be tunneling spin injection minus flip relaxation,
\(J=\partial F/\partial\boldsymbol\mu\), and let
\(\mathbf h=\partial\bar w/\partial\boldsymbol\mu\), where \(\bar w\) is the
conditional mean gate-work rate in kelvin per second. In the leading extensive
large-island closure, an event with spin increment \(\mathbf q\) has screened
mark

\[
m=w-\mathbf h^{\mathsf T}J^{-1}\mathbf q.
\]

This is the direct work plus the integrated future work caused by the event's
spin perturbation. It uses the full Jacobian, including spin relaxation.

If \(r_\alpha^\pm\) are stationary forward/reverse rates per unit size, then

\[
\frac{C_2}{\Lambda}
=k_B^2\left[
\sum_\alpha(r_\alpha^++r_\alpha^-)m_\alpha^2
+\sum_\beta r_\beta^{\rm flip}m_\beta^2\right],
\]

\[
\frac{C_3}{\Lambda}
=k_B^3\left[
\sum_\alpha(r_\alpha^+-r_\alpha^-)m_\alpha^3
+\sum_\beta r_\beta^{\rm flip,signed}m_\beta^3\right].
\]

The first result is converted to pW\({}^2\)s with \(10^{24}\), and the second
to pW\({}^3\)s\({}^2\) with \(10^{36}\). All harmonics, sidebands, spin
channels, Pauli factors, and flip energies are included. The signed flip rate
is the rate for \(s\to-s\) minus that for \(-s\to s\).

These are the leading extensive Poisson/linear-response formulas for the
specified limit: scale both \(\nu\) and the number of independent cells by
\(\Lambda\), reach stationarity, take the long-time cumulant rate, then divide
by \(\Lambda\). Conditional event counts are Poisson, but centering is over
the stationary spin ensemble. Thus this is not conditional shot noise, not the
second moment of mean power, and not a Gaussian third moment. At \(a=0\),
\(\mathbf h=0\) and every gate-work mark is zero, so both gate statistics
vanish.

## Assumptions retained

1. Weak independent cells justify leading golden-rule single-electron rates and
   incoherent addition across transverse channels.
2. Oscillator lines are sharp and thermally reset locally; all final Fock states
   are summed without expanding any coupling.
3. Proximity parents supply static singlet gaps/phases only, with no
   quasiparticle, spin, heat, or dc electrical path.
4. Fast local equilibration fixes the Fermi forms and temperatures; only the two
   spin differences are slow internal states.
5. Spin flips exchange angular momentum with the lattice at equal excitation
   energy and are not detector heat channels.
6. The rotating barrier is the only Floquet work source: there is no voltage,
   Zeeman field, spin-orbit term, or compensating phase shift.
7. Reversible interaction energy returns after a cycle and is absent from the
   cycle-averaged mean and zero-frequency cumulants.

