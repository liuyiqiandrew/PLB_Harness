# Governing derivation and assumptions

## 1. Scope and fixed conventions

The prediction is a weak-tunnelling calculation for two proximitized, noninteracting
islands.  Energies below are expressed in kelvin (an energy `x` in these equations
means `k_B x` joules), while rates are in inverse seconds.  The only fitted
quantity is the normal-state conductance `G`, in microsiemens.  All other quantities
are fixed apparatus inputs.

The useful conversion factors are

\[
 k_B=1.380649\,10^{-23}\ J/K,\qquad
 e=1.602176634\,10^{-19}\ C,
\]

\[
 1\ J^2/s=10^{24}\ pW^2 s,qquad
 1\ J^3/s=10^{36}\ pW^3 s^2.
\]

The prescribed induced gaps are

\[
d_L(T_L)=1.764(1.2)\tanh\!\left[1.74\sqrt{1.2/T_L-1}\right],
\]

\[
d_R(T_R)=1.764(1.9)\tanh\!\left[1.74\sqrt{1.9/T_R-1}\right].
\]

For island (j\), spin (s=\pm1), and positive quasiparticle energy
\(E\ge d_j\),

\[
 f_{js}(E)=\frac{1}{1+\exp[(E-s\mu_j)/T_j]},
 \qquad
 N_j(E)=\frac{E}{\sqrt{E^2-d_j^2}}.
\]

The supplied positive-energy DOS per spin is \(\nu N_j(E)\), with
\(\nu=10^6\) states/K.  It already includes both signs of the normal-state
dispersion; no extra factor of two is inserted into this DOS.

The tunnelling approximation is leading nonzero order in each elementary-cell
transparency.  Cells have orthogonal channels, so their rates add incoherently.
The phase drive, oscillator states, and quasiparticle distributions are stationary
over a measurement cycle.  The parent is an infinite-gap, rigid singlet source:
it fixes the induced gap and phase but supplies no quasiparticles, spin, or steady
electrical power.

## 2. Gap and spin relaxation

The spin imbalance on island (j) is

\[
 S_j=N_{j\uparrow}-N_{j\downarrow}
 =\nu\int_{d_j}^{\infty}N_j(E)
       [f_{j+}(E)-f_{j-}(E)]\,dE.                       \tag{1}
\]

The single-state flip rates are

\[
 r_{j,s\to-s}(E)=\frac{f_{js}(E)[1-f_{j,-s}(E)]}{2\tau_j(E)},
 \qquad
 \tau_j(E)=\tau_n\frac{E}{\sqrt{E^2-d_j^2}},
\]

with \(\tau_n=10^{-5}\) s.  A flip changes (S_j) by (-2s).  Consequently,
the deterministic spin loss is

\[
 R_j^{\rm flip}(\mu_j)=
 \nu\int_{d_j}^{\infty}\frac{N_j(E)}{\tau_j(E)}
       [f_{j+}(E)-f_{j-}(E)]\,dE
 =\frac{\nu}{\tau_n}\int_{d_j}^{\infty}[f_{j+}-f_{j-}],dE.       \tag{2}
\]

The cancellation (N_j(E)/\tau_j(E)=1/\tau_n) is important.  An equivalent
closed form for the final integral is

\[
 R_j^{\rm flip}=\frac{\nu T_j}{\tau_n}
 \left\{\log[1+e^{(\mu_j-d_j)/T_j}]
       -\log[1+e^{(-\mu_j-d_j)/T_j}]\right\}.             \tag{3}
\]

The stationary spin potentials are not inputs.  They solve, simultaneously,

\[
 0=I_j^{\rm tun}(\mu_L,\mu_R)-R_j^{\rm flip}(\mu_j),
 \qquad j=L,R,                                             \tag{4}
\]

where (I_j^{\rm tun}) is the signed spin injection from all contact channels.
Fast recombination/excitation maintains the two Fermi forms and zero common
quasiparticle chemical potential, but conserves (S_j); it therefore does not
appear as a spin source or sink in (4).

## 3. Fourier components of the rotating barrier

Using the stated laboratory spin basis,

\[
 \sigma_x\cos\Omega t+\sigma_y\sin\Omega t
 =\begin{pmatrix}0&e^{-i\Omega t}\\e^{i\Omega t}&0\end{pmatrix}.
\]

Thus the tunnelling matrix has a static spin-conserving component and two
single-harmonic spin-flip components:

\[
 T(t)=t_0\left[I+a e^{-i\Omega t}|\uparrow\rangle\langle\downarrow|
                  +a e^{i\Omega t}|\downarrow\rangle\langle\uparrow|\right].
                                                               \tag{5}
\]

Let (n=0,+1,-1) denote the corresponding Floquet harmonic, with gate work

\[
 w_n=nE_\Omega,\qquad E_\Omega=\hbar\Omega/k_B.
\]

The normalized weights are fixed by the matrix elements in (5): the two static
spin-conserving channels each carry the common one-half normalization, while
each allowed rotating spin-flip harmonic carries (a^2/2).  This is just a
normalization convention in which the unmodulated, two-spin conductance is `G`;
the physical matrix-element factor is (1) or (a^2), respectively.  The
harmonic's spin labels are those selected by the corresponding matrix element.
For pair creation, the static component selects opposite-spin members of a
singlet and the rotating component selects the same-spin labels allowed by the
spin-flip matrix element.  No other harmonics occur at this order.

## 4. Oscillator sidebands and anomalous coherence

For a mode of energy (E_0=24) K, let (m) be its initial Fock state and
\(\ell=m'-m\) its final-minus-initial occupation.  Its thermal probability is

\[
 p_m=(1-e^{-E_0/T_{\rm osc}})e^{-mE_0/T_{\rm osc}}.       \tag{6}
\]

For the complete first-mode operator (D_0), define

\[
 P^{(0)}_\ell=\sum_m p_m|\langle m+\ell|D_0|m\rangle|^2,
 \qquad
 C^{(0)}_\ell=\sum_m p_m\langle m+\ell|D_0|m\rangle^2.  \tag{7}
\]

The first quantity weights ordinary quasiparticle rates.  The second is the
thermal anomalous matrix-element sum required when the two singlet tunnelling
amplitudes interfere.  In particular, the phase-sensitive factor is generally
\(C_\ell/P_\ell\), not one and not a probability sign.

For the basic linear coupling,

\[
 D_0=e^{i\sqrt{\rho}X},\qquad X=b+b^\dagger.
\]

For the optional nonlinear coupling,

\[
 D_0=e^{i(\sqrt{\rho}X+\eta X^2)},\qquad
 \eta={\tt quadratic\_coupling},                         \tag{8}
\]

and for nonzero ordered momentum coupling,

\[
 D_0=e^{i(\sqrt{\rho}X+\eta X^2)}e^{i\chi P},
 \quad P=i(b^\dagger-b),\quad [X,P]=2i.                  \tag{9}
\]

The factors in (9) act right-to-left on a ket.  They must not be replaced by a
single exponential because (X) and (P) do not commute.  Equations (7)-(9)
are exact in \(\rho,\eta,\chi\); no coupling expansion is allowed.

If the optional 48 K mode is present, define analogous (P^{(1)}_q,C^{(1)}_q)
with (E_1=48) K and its thermal state.  Joint sidebands are

\[
 \ell=(\ell_0,\ell_1),\qquad
 E_\ell=24\ell_0+48\ell_1,
\]

\[
 P_\ell=P^{(0)}_{\ell_0}P^{(1)}_{\ell_1},
 \qquad C_\ell=C^{(0)}_{\ell_0}C^{(1)}_{\ell_1}.            \tag{10}
\]

The final oscillator state is unobserved, so all allowed sidebands are summed.
Thermal detailed balance gives (P_{-\ell}=P_\ell e^{-E_\ell/T_{\rm osc}})
with the corresponding multi-mode interpretation.  Oscillator energy is not
counted as gate work.

## 5. Electronic transition channels

Choose a forward orientation in which a quasiparticle is transferred from R to
L, or a pair is created.  Let (E_\ell) be the signed oscillator energy change
(positive when the final oscillator state is higher).  For a sideband/harmonic
label ((n,\ell)), energy conservation in kelvin is

\[
 E_R-E_L=E_\ell-nE_\Omega\quad\text{(single-quasiparticle transfer)},
                                                               \tag{11}
\]

and

\[
 E_L+E_R=nE_\Omega-E_\ell\quad\text{(pair creation)}.       \tag{12}
\]

Only (E_L\ge d_L,E_R\ge d_R) are included.  A transfer channel exists above
its shifted gap edge; a pair channel exists only when the right side of (12) is
at least (d_L+d_R).  The reverse event has labels ((-n,-\ell)) and the
opposite spin/energy/work changes.  Equivalently, for every event the bookkeeping
rule is (Delta E_L+Delta E_R+E_\ell=nE_\Omega).

The BCS density-of-states and coherence numerator for each channel are

\[
 {E_LE_R+\zeta_\alpha\,d_Ld_R\cos\phi\over
  \sqrt{E_L^2-d_L^2}\sqrt{E_R^2-d_R^2}},                 \tag{13}
\]

where the sign \(\zeta_\alpha\) is determined by the Bogoliubov coherence
combination.  With the phase convention in the apparatus, the static
quasiparticle-transfer combination has the minus sign and the rotating
spin-flip transfer combination has the plus sign; for pair creation the signs
are reversed.  The corresponding anomalous term is multiplied by
\(\operatorname{Re}[C_\ell e^{-i\phi}]) (with the appropriate normalized
coherence (C_\ell/P_\ell)) while the normal term is multiplied by (P_\ell).
This retains the full singlet interference and makes the effect of
\(\phi\mapsto\phi+\pi\) explicit.

Let \(K_\alpha(E_L,E_R)\,dE\) denote the positive Golden-rule spectral measure
obtained from (13), the DOS, the harmonic matrix-element weight, and the
conductance normalization.  The normalization is fixed by requiring that when
the gaps, drive, and oscillator coupling are removed, the static two-spin
contact has conductance `G`.  There is no independent fitted tunnel amplitude.
The measures are integrated over the allowed energy continuum; the sharp-line
assumption makes different ((n,\ell)) channels incoherent except for the
within-channel BCS anomalous interference already in (13).

For a transfer channel with spin labels (s_L,s_R), the forward and reverse
rates per spectral element have the structure

\[
 r_\alpha^+=K_\alpha P_\ell f_{R s_R}(E_R)[1-f_{L s_L}(E_L)],
\]

\[
 r_\alpha^-=K_\alpha P_{-\ell} f_{L s_L}(E_L)[1-f_{R s_R}(E_R)]. \tag{14}
\]

For pair creation/annihilation they are instead

\[
 r_\alpha^+=K_\alpha P_\ell[1-f_{L s_L}(E_L)][1-f_{R s_R}(E_R)],
\]

\[
 r_\alpha^-=K_\alpha P_{-\ell}f_{L s_L}(E_L)f_{R s_R}(E_R). \tag{15}
\]

The phase-sensitive part of (K_\alpha) is understood as in (13); equivalently,
one can separate (K_\alpha) into a normal (P_\ell E_LE_R) part and an
anomalous (\operatorname{Re}(C_\ell e^{-i\phi})d_Ld_R) part before applying
(14) or (15).  This is necessary for nonlinear and ordered oscillator operators,
for which (C_\ell) need not be real or equal to (P_\ell).

For each event, use the actual changes in quasiparticle spin and energy.  In the
forward transfer orientation, a created L quasiparticle and removed R
quasiparticle give

\[
 \Delta S=(+s_L,-s_R),\qquad
 \Delta E_L=+E_L,
\]

while pair creation gives

\[
 \Delta S=(+s_L,+s_R),\qquad \Delta E_L=+E_L.
\]

The reverse event has the opposite changes.  The gate work is

\[
 \Delta W_{\rm gate}=k_B nE_\Omega                       \tag{16}
\]

for the forward event and its negative for the reverse event.  With (11)-(12),
energy conservation reads gate work plus initial electronic energy equals final
electronic energy plus oscillator-bath energy.  It is therefore not correct to
add oscillator heat to the gate-work record.

The electronic heat readout is the energy lost by L, so an event contributes

\[
 q_L=-\Delta E_L                                  \tag{17}
\]

and the reverse contributes the opposite.  This readout does not subtract
\(\mu_j\Delta S_j\): the spin potentials are internal stationary variables, not
external chemical-work reservoirs.

## 6. Mean readout and phase contrast

For a stationary solution of (4), the ordinary mean is

\[
 Q_L(G;\text{input})=\sum_\alpha\int
       [r_\alpha^+q_{L,\alpha}+r_\alpha^-(-q_{L,\alpha})],dE,
                                                               \tag{18}
\]

including every harmonic, sideband, spin channel, and pair channel.  The sum of
all cells is already represented by the conductance factor `G`.  Convert (18)
from J/s to pW.  At (a=0), there are no gate-work harmonics and the stationary
solution has \(\mu_L=\mu_R=0\), but an ordinary heat current can remain when
the temperatures differ.

For `statistic="phase_contrast"`, solve (4) independently for the two phase
preparations and evaluate (18) twice:

\[
 Q_{\rm pc}=\frac{Q_L(\phi)-Q_L(\phi+\pi)}{2}.            \tag{19}
\]

The second preparation is not allowed to reuse the first preparation's spin
potentials.  The phase is reduced modulo (2\pi) only after forming the second
phase.

## 7. Calibration and conductance fit

The supplied calibration has 144 records, all with the default statistic
`mean`, (a=0), \(E_\Omega=0.3) K by default, and zero oscillator coupling.
There are eight left temperatures, nine right temperatures, and phases
\(\phi=\pm\pi/2\).  Thus calibration only constrains the scalar normal-state
conductance; it does not fit spin potentials, oscillator parameters, or any
optional coupling.

Let (F_i) be the predicted pW per microsiemens for calibration record (i),
including the zero-drive stationary heat calculation, and let (y_i,\sigma_i)
be its supplied value and uncertainty.  The fit is the bounded weighted
least-squares problem

\[
 \widehat G=\arg\min_{20\le G\le80}
 \sum_i\left({GF_i-y_i\over\sigma_i}\right)^2.            \tag{20}
\]

For these unmodulated records (F_i) is independent of (G) and the unconstrained
solution is the weighted linear estimator

\[
 \widehat G_0={\sum_iF_i y_i/\sigma_i^2\over
                    \sum_iF_i^2/\sigma_i^2},
\]

clipped to the stated interval if necessary.  The public input schema and the
starter implementation are not part of this derivation and remain unchanged.

## 8. Gate-work noise

At finite size, let (S=(S_L,S_R)) be the extensive spin state.  Tunnelling and
spin-flip events are conditionally independent Poisson events with the rates
above and the flip rates in section 2.  Each tunnel event carries the mark
\(w_\alpha=\Delta W_{\rm gate}\); each spin flip has (w=0) and changes the
corresponding (S_j) by (-2s).  Fast recombination and temperature
equilibration conserve (S) and produce no counted event.

The requested macroscopic object is defined by scaling both the DOS and number
of cells by \(\Lambda\), so the total conductance is \(\Lambda G\), taking the
long-time limit first, and then dividing by \(\Lambda\).  This keeps the
stationary intensive spin state fixed.  A precise governing construction is the
tilted finite-size generator

\[
 (\mathcal L_{\theta,\Lambda}g)(S)=
 \sum_{\alpha}R_{\alpha,\Lambda}(S)
 \left[e^{\theta w_\alpha}g(S+\Delta S_\alpha)-g(S)\right], \tag{21}
\]

where the sum includes forward and reverse tunnelling channels and both
directions of every stochastic spin flip.  If \(\lambda_\Lambda(\theta)) is
the dominant eigenvalue, then

\[
 C_k^{\rm gate}=\left.\lim_{\Lambda\to\infty}{1\over\Lambda}
 {\partial^k\lambda_\Lambda(\theta)\over\partial\theta^k}\right|_{\theta=0},
 \qquad k=2,3.                                             \tag{22}
\]

The first derivative is the stationary mean gate power, the second is
\(\lim\operatorname{Var}(W)/t\), and the third is the requested centered third
cumulant rate.  The exponential mark uses joules in (21).  Equation (22)
automatically includes state fluctuations, feedback of spin populations on all
Pauli factors, spin-flip noise, and the full stationary centering.

For a practical leading macroscopic calculation, write the intensive state as
\(x=S/\Lambda\).  Let (r_\alpha(x)) be each event rate per size, (v_\alpha)
its finite spin increment, and (w_\alpha) its work mark.  Define

\[
 F(x)=\sum_\alpha r_\alpha(x)v_\alpha,\quad
 j(x)=\sum_\alpha r_\alpha(x)w_\alpha,\quad
 A=\partial_xF|_{x_*},\quad b=\partial_xj|_{x_*},
\]

at the stationary (F(x_*)=0).  The zero-frequency linear state response solves

\[
 A^Tp=-b.                                                   \tag{23}
\]

The leading second cumulant can then be written as the sum of squared screened
marks

\[
 C_2^{\rm gate}=\sum_\alpha r_\alpha(x_*)
        [w_\alpha+p^Tv_\alpha]^2.                          \tag{24}
\]

Spin flips appear in (24) with (w=0), so omitting their population noise is
incorrect.  Formula (24) is a zero-frequency result with no extra factor of two;
it reduces to the usual independent-Poisson sum when the rates do not depend on
spin state.  An exact implementation may evaluate (22) directly.  For the third
cumulant, the independent-Poisson expression
\(\sum r_\alpha[w_\alpha+p^Tv_\alpha]^3) is only the linear-response screened
approximation: the exact leading coefficient from (22) also retains the
nonlinear state dependence and the finite-size spin fluctuations.  In either
case, (a=0\) makes every (w_\alpha=0), so both gate statistics vanish
identically.

## 9. Assumptions that must remain active

* No Zeeman field, spin-orbit coupling, charging energy, lifetime broadening,
  phonon path, photon path, or quasiparticle leakage into the parents is added.
* The parent-imposed gaps use the prescribed temperature law even when
  \(\mu_j\ne0\); quasiparticle populations do not renormalize the gap.
* The oscillator baths reset each local oscillator to the stated thermal state,
  with sharp lines and transition rates much slower than bath equilibration.
* All sidebands and all allowed pair thresholds are included without expanding
  in oscillator coupling.  Different transverse cells do not interfere.
* The phase controller fixes the phase difference in the island Hamiltonians but
  does not cancel a thermal mean phase of the contact operator.
* Gate work, oscillator-bath heat, and local recombination/thermostat energy are
  not extra detector channels for the ordinary heat readout.
* The calibration fit determines only `G`; no spin or oscillator state is fitted.
