# Governing derivation and assumptions

## 1. Scope, inputs, and calibration

All excitation energies, gaps, spin potentials, oscillator energies, and the
drive energy below are expressed in kelvin. A physical energy is obtained by
multiplying by \(k_B\). The fitted conductance \(G\) is in microsiemens and
includes both spin channels and all elementary cells at zero modulation and
zero oscillator coupling.

The documented defaults are

\[
 a=0,\quad \epsilon_\Omega=\hbar\Omega/k_B=0.3\ {\rm K},\quad
 \rho=0,\quad T_o=12\ {\rm K},\quad
 \rho_1=0,\quad \eta=0,\quad \chi=0,
\]

where \(\rho_1\) denotes secondary_coupling, \(\eta\) denotes
quadratic_coupling, and \(\chi\) denotes momentum_coupling. The default
statistic is mean.

The calibration data contain 144 records. Every record has only
left_temperature, right_temperature, and phase; hence every calibration
point is an unmodulated, oscillator-decoupled ordinary-mean measurement. The
sole fitted parameter is therefore \(G\), obtained from the weighted residual

\[
 \chi^2(G)=\sum_r
 \left[\frac{Q_{L,r}(G)-y_r}{\sigma_r}\right]^2,
 \qquad 20\leq G\leq80\ \mu{\rm S}.
\]

The optional statistics and optional oscillator/operator couplings are
predictions of the same fitted model; they are not additional fitted states or
parameters.

## 2. Local quasiparticle thermodynamics and spin balance

For island \(j\in\{L,R\}\), the prescribed induced gap in kelvin is

\[
 d_j(T_j)=1.764T_j^*\tanh\!\left[1.74
 \sqrt{T_j^*/T_j-1}\right],
 \qquad (T_L^*,T_R^*)=(1.2,1.9)\ {\rm K}.
\]

The positive-energy density of states for each spin is

\[
 \mathcal N_j(E)=\frac{E}{\sqrt{E^2-d_j^2}},
 \qquad E\geq d_j,
\]

and includes both signs of the normal-state dispersion. With spin label
\(s=+1\) for up and \(s=-1\) for down,

\[
 f_{j,s}(E)=\frac{1}{1+\exp[(E-s\mu_j)/T_j]}.
\]

The spin-polarization state is equivalently represented by

\[
 S_j=\nu\int_{d_j}^{\infty} dE\,\mathcal N_j(E)
       [f_{j,+}(E)-f_{j,-}(E)].
\]

The specified spin-flip collision rates for one state are

\[
 r_{j,s\to-s}(E)=\frac{f_{j,s}(E)[1-f_{j,-s}(E)]}{2\tau_j(E)},
 \qquad
 \tau_j(E)=\tau_n\frac{E}{\sqrt{E^2-d_j^2}}.
\]

The associated mean change of \(S_j\) is

\[
 B_j^{\rm flip}
 =\frac{\nu}{\tau_n}\int_{d_j}^{\infty}dE\,
     [f_{j,-}(E)-f_{j,+}(E)]
 =-\frac{\nu}{\tau_n}\,I_j(\mu_j),
\]

where the cancellation \(\mathcal N_j(E)/\tau_j(E)=1/\tau_n\) has been used,
and

\[
 I_j(\mu)=T_j\left\{
 \log[1+e^{(\mu-d_j)/T_j}]
 -\log[1+e^{(-\mu-d_j)/T_j}]
 \right\}.
\]

There is no externally imposed \(\mu_j\). For any selected experiment, the
stationary values solve the two coupled balances

\[
 0=B_j^{\rm tun}(\mu_L,\mu_R)+B_j^{\rm flip}(\mu_j),
 \qquad j=L,R,
\]

where \(B_j^{\rm tun}\) is obtained by summing the spin change of every
tunnelling event below. The gap remains the prescribed function of temperature
even when \(\mu_j\ne0\).

## 3. Tunnelling harmonics and oscillator sidebands

The rotating spin matrix can be written as

\[
 T(t)=t_0\left[I+a\begin{pmatrix}0&e^{-i\Omega t}\\
 e^{i\Omega t}&0\end{pmatrix}\right].
\]

Thus the static harmonic \(n=0\) conserves spin, while the two driven
harmonics \(n=\pm1\) flip spin. Use the convention in which an event carrying
harmonic \(n\) receives gate work

\[
 w_n=n\epsilon_\Omega,
\]

and, after an oscillator energy change \(\ell\epsilon_0\), has the electronic
energy relation

\[
 E_R=E_L+n\epsilon_\Omega-\ell\epsilon_0,
 \qquad \epsilon_0=24\ {\rm K}.
\]

With this convention the quasiparticle transfer assignments are

\[
 n=0: (s_L,s_R)=(+,+),(-,-),
 \qquad
 n=+1: (-,+),
 \qquad
 n=-1: (+,-).
\]

The pair-creation assignments are

\[
 n=0: (s_L,s_R)=(+,-),(-,+),
 \qquad
 n=+1: (+,+),
 \qquad
 n=-1: (-,-).
\]

Relative to the total unmodulated conductance, each static spin channel has
weight \(1/2\), and each driven channel has weight \(a^2/2\). These factors
come from the Fourier amplitudes of the stated \(T(t)\), together with the
normalization that \(G\) includes both static spin channels.

For one oscillator, let \(D\) be the exact specified oscillator operator and
let

\[
 p_m=(1-r)r^m,\qquad r=e^{-\epsilon_0/T_o}.
\]

The thermal sideband probability and anomalous sideband amplitude are

\[
 P_\ell=\sum_{m\geq\max(0,-\ell)}p_m
 \left|\langle m+\ell|D|m\rangle\right|^2,
 \qquad
 C_\ell=\sum_{m\geq\max(0,-\ell)}p_m
 \left(\langle m+\ell|D|m\rangle\right)^2.
\]

The probability \(P_\ell\) multiplies ordinary quasiparticle rates. The
coherent quantity \(C_\ell\), through \(\operatorname{Re}(C_\ell e^{-i\phi})\),
multiplies the anomalous singlet contribution. Final oscillator states are
unobserved, so amplitudes are summed only within the same final-state channel;
different transverse cells add incoherently.

For the optional second mode, with \(\epsilon_1=48\) K, use independent thermal
matrix elements and combine sidebands with total recoil

\[
 \ell\epsilon_0=\ell_0\epsilon_0+\ell_1\epsilon_1
 =(\ell_0+2\ell_1)\epsilon_0.
\]

Thus \(P_\ell\) and \(C_\ell\) are the corresponding probability and coherent
convolution over \((\ell_0,\ell_1)\). For the first mode,

\[
 D_1=
 \begin{cases}
 \exp[i(\sqrt\rho X+\eta X^2)],&\chi=0,\\[2mm]
 \exp[i(\sqrt\rho X+\eta X^2)]\exp(i\chi P),&\chi\ne0,
 \end{cases}
\]

with \(X=b+b^\dagger\), \(P=i(b^\dagger-b)\), and the full operator is
\(D_1\exp[i\sqrt{\rho_1}(c+c^\dagger)]\). When \(\chi\ne0\), the displayed
operator order is part of the definition and must not be replaced by a single
exponential using a commuting-quadrature approximation. No expansion in
\(\rho\), \(\eta\), \(\chi\), or \(\rho_1\) is justified.

## 4. BCS transition kernels and conditional rates

For a channel with quasiparticle energies \(E_L,E_R\) and spins
\(s_L,s_R\), the singlet-coherent spectral kernel is

\[
 \mathcal K_{s_Ls_R}(E_L,E_R;\phi)=
 \frac{E_LE_R-s_Ls_R\,d_Ld_R\cos\phi}
 {\sqrt{E_L^2-d_L^2}\sqrt{E_R^2-d_R^2}}.
\]

The sign follows from the singlet pairing: it is negative for a static
spin-conserving transfer and positive for a static opposite-spin pair process;
the driven spin-flip channels have the corresponding opposite sign. For a
sideband, the phase factor is replaced by

\[
 \cos\phi\longrightarrow
 \operatorname{Re}\left[\frac{C_\ell}{P_\ell}e^{-i\phi}\right]
\]

when \(P_\ell>0\). Equivalently, multiply the full kernel by \(P_\ell\) and
replace its anomalous term by \(\operatorname{Re}(C_\ell e^{-i\phi})\). This
form is also valid for nonlinear and ordered oscillator operators.

Let \(\mathcal C_\Gamma\) denote the golden-rule conversion from the
conductance-normalized dimensionless energy integral to a rate. With \(G\) in
microsiemens,

\[
 \mathcal C_\Gamma=2\times10^{-6}\frac{k_B}{e^2},
 \qquad
 \mathcal C_Q=\mathcal C_\Gamma k_B
 =2\times10^{6}\left(\frac{k_B}{e}\right)^2
 \frac{\rm pW}{\mu{\rm S}\,{\rm K}^2}.
\]

The factor of two is the normalization for the two spin channels; the channel
weights above prevent double counting.

For a transfer event \(L\to R\), define \(E_R=E_L+n\epsilon_\Omega-\ell\epsilon_0\),
and integrate over the domain \(E_L\ge d_L\), \(E_R\ge d_R\). Its differential
rate has the structure

\[
 dr_{LR}=\mathcal C_\Gamma G\,g_{n,s_Ls_R}
 \left[P_\ell\mathcal K_{s_Ls_R}\right]
 f_{L,s_L}(E_L)[1-f_{R,s_R}(E_R)]\,dE_L,
\]

where \(g_{n,s_Ls_R}\) is \(1/2\) for allowed \(n=0\) channels and \(a^2/2\)
for allowed \(n=\pm1\) channels. The reverse event uses the reverse sideband
\(P_{-\ell}\), interchanges the Fermi blocking factors, and has work
\(-n\epsilon_\Omega\).

For pair creation, the allowed energy relation is

\[
 E_L+E_R=n\epsilon_\Omega-\ell\epsilon_0,
\]

with both energies above their gaps. The creation and annihilation rates are,
respectively,

\[
\begin{aligned}
 dr_{\rm cr}&=\mathcal C_\Gamma G\,g_{n,s_Ls_R}
 [P_\ell\mathcal K_{s_Ls_R}]
 [1-f_{L,s_L}][1-f_{R,s_R}]\,dE_L,\\
 dr_{\rm an}&=\mathcal C_\Gamma G\,g_{n,s_Ls_R}
 [P_{-\ell}\mathcal K_{s_Ls_R}]
 f_{L,s_L}f_{R,s_R}\,dE_L.
\end{aligned}
\]

The upper integration limit for creation is
\(E_L\le n\epsilon_\Omega-\ell\epsilon_0-d_R\). These formulas are the
leading \(O(|t_0|^2)\) single-electron rates. They include Pauli blocking,
both directions, every sideband, and all anomalous singlet interference.

For every event, record the changes in island spin and in the measured
quantities. For \(L\to R\) transfer,

\[
 \Delta S=(-s_L,+s_R),\qquad \Delta q_L=+E_L.
\]

For the reverse transfer, all signs reverse. Pair creation has

\[
 \Delta S=(+s_L,+s_R),\qquad \Delta q_L=-E_L,
\]

and annihilation reverses these changes. Here \(\Delta q_L\) is the energy lost
by L in kelvin; this convention makes energy delivered to L negative, matching
the ordinary readout definition.

The stationary tunnelling spin injection is

\[
 B_j^{\rm tun}=\sum_\alpha r_\alpha\Delta S_{j,\alpha},
\]

where the sum includes all energy integrals and all event directions. The
ordinary mean heat readout is

\[
 Q_L=\mathcal C_QG\sum_\alpha\int
 r_\alpha\,\Delta q_{L,\alpha},
\]

reported in pW after using kelvin energies. Gate work and oscillator-bath
exchange are not added as separate heat-detector terms. Reversible interaction
energy has no net contribution over a full drive period.

## 5. Mean and phase contrast

For mean, solve the two spin balances at the supplied phase and insert that
stationary state into the heat sum above. If the drive is off, every event has
\(n=0\), so gate work is identically zero even when static oscillator sidebands
are present.

For phase_contrast, solve the spin balances independently at \(\phi\) and at
\(\phi+\pi\), not by reusing the first solution. Then return

\[
 Q_{\rm pc}=\frac{Q_L(\phi)-Q_L(\phi+\pi)}{2}.
\]

The phase shift changes the anomalous term's sign, and it can also change each
stationary spin state through the spin-balance equations.

## 6. Gate-work noise and third cumulant

The gate detector assigns only the classical-drive work to an event:

\[
 w_\alpha=n_\alpha k_B\epsilon_\Omega.
\]

Oscillator recoil, electronic heat, and spin changes are not separately added
to this record. Reverse events have \(-w_\alpha\). All events with \(n=0\)
have zero gate work.

At finite size, define the extensive spin state \(S\) and conditional event
rates \(r_\alpha(S)\). Include the spin-flip events with

\[
 dr_{j,s\to-s}(E)=
 \frac{\nu\mathcal N_j(E)}{2\tau_j(E)}
 f_{j,s}(E)[1-f_{j,-s}(E)]\,dE,
 \qquad \Delta S_j=-2s.
\]

Conditional on the spin populations, all tunnel and flip event counts are
independent Poisson processes. The exact finite-size tilted generator for the
gate record is therefore

\[
 (\mathcal L_zF)(S)=
 \sum_{\alpha\in{\rm tun}}r_\alpha(S)
 \left[e^{z w_\alpha}F(S+\Delta S_\alpha)-F(S)\right]
 +\sum_{\beta\in{\rm flip}}r_\beta(S)
 \left[F(S+\Delta S_\beta)-F(S)\right].
\]

The long-time cumulants are derivatives of the dominant eigenvalue of this
generator at \(z=0\). To implement the prescribed macroscopic limit, replace
\(\nu\) and the number of cells by \(\Lambda\nu\) and \(\Lambda\) times their
original values, respectively, hold \(G\) per size factor fixed, reach
stationarity first, and take

\[
 C_k=\lim_{\Lambda\to\infty}\frac1\Lambda
 \lim_{t\to\infty}\frac{\kappa_k[W_{\rm gate}(t)]}{t}.
\]

Here \(C_2\) is reported in \({\rm pW}^2{\rm s}\) and \(C_3\) in
\({\rm pW}^3{\rm s}^2\). There is no additional factor of two, and the
centering is over the full stationary ensemble, including spin flips and
tunnelling-induced spin fluctuations.

### Linear stationary-response form

For the supplied leading macroscopic closure, let \(\boldsymbol\mu_*\) be the
stationary solution and define

\[
 \mathbf B(\boldsymbol\mu)=\sum_\alpha r_\alpha\Delta\mathbf S_\alpha
 +\sum_\beta r_\beta\Delta\mathbf S_\beta,
 \qquad
 J=\left.\frac{\partial\mathbf B}{\partial\boldsymbol\mu}\right|_{\boldsymbol\mu_*},
\]

and let \(m(\boldsymbol\mu)=\sum_{\alpha\in{\rm tun}}r_\alpha w_\alpha\) be
the conditional mean gate-power rate. Define the stationary response row

\[
 \mathbf h=\left.\frac{\partial m}{\partial\boldsymbol\mu}\right|_{\boldsymbol\mu_*}
 J^{-1}.
\]

For each event define its spin-screened work mark

\[
 z_\alpha=w_\alpha-\mathbf h\,\Delta\mathbf S_\alpha,
 \qquad
 z_\beta=-\mathbf h\,\Delta\mathbf S_\beta
 \quad\text{for a flip }\beta.
\]

Then the independent-event, linear-response estimates are

\[
 C_2^{\rm LR}=\sum_\alpha r_\alpha z_\alpha^2
 +\sum_\beta r_\beta z_\beta^2,
 \qquad
 C_3^{\rm LR}=\sum_\alpha r_\alpha z_\alpha^3
 +\sum_\beta r_\beta z_\beta^3.
\]

The response form is a closure based on the linear stationary spin response;
the tilted generator above is the governing definition if nonlinear
finite-size corrections to the third cumulant are retained. In particular, the
third cumulant must not be computed by cubing a Gaussian spin approximation or
by conditioning on fixed spin potentials.

## 7. Assumptions retained by the derivation

1. The contact is weak: only leading single-electron \(O(|t_0|^2)\) rates are
   retained. Higher-order coherent condensate transfer is omitted.
2. Cells have orthogonal transverse channels, so rates add and there is no
   cross-cell amplitude interference. The many-cell limit is compatible with
   sharp oscillator lines because each cell can be arbitrarily weak.
3. Local scattering is fast enough to maintain the two Fermi forms, while spin
   relaxation and tunnelling are slow. The only slow internal variables are
   \(S_L,S_R\), or equivalently \(\mu_L,\mu_R\).
4. Parent condensates fix the gaps and pairing phases but exchange neither
   quasiparticles nor spin. The phase controller supplies no dc electrical
   power and does not remove oscillator or nonlinear contact phases.
5. Oscillator baths reset each mode to the supplied thermal state between rare
   transitions. All sharp sidebands and all allowed final oscillator states
   are included without a coupling expansion.
6. The gate is a prescribed classical drive. Its work is counted only through
   Floquet harmonic \(n\); oscillator heat is a distinct unobserved bath
   exchange and is not folded into gate work.
7. Spin-flip events exchange angular momentum with the lattice at equal
   quasiparticle energy and carry no gate work. Recombination and thermostat
   ports conserve the spin difference and are not detector channels.
8. The prescribed spectral-separation ranges justify resolving the gap edges
   and sidebands independently; they do not justify dropping any allowed
   sideband or anomalous contribution.
