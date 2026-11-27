# Derivation audit: switched-contact small-mass calorimetry

## 1. Notation and assumptions

Let \(x,y\in[0,2\pi)\) with periodic boundary conditions, and write

\[
 F=(F_x,F_y),\qquad \rho_d=\texttt{drag_ratio},\qquad
 h(x)=1+C\cos(kx),
\]

where \(C=\texttt{contrast}\), \(k=\texttt{wavenumber}\), and
\(T_0=\texttt{temperature}\). For contact label \(s\), define

\[
 a_s=1+sB,\qquad T_s(x)=T_0a_sh(x),
\]

with \(B=\texttt{bath_contrast}\). The common friction is

\[
 \gamma_x=\gamma=\texttt{friction},\qquad
 \gamma_y=\rho_d\gamma
\]

for the two-contact apparatus. In the cyclic apparatus,

\[
 \gamma_{x,s}=\gamma(1+sD),\qquad
 \gamma_{y,s}=\rho_d\gamma_{x,s},
\]

where \(D=\texttt{contact_drag_contrast}\), defaulting to zero. Let

\[
 \Gamma_s=\begin{pmatrix}\gamma_{x,s}&0\\0&\gamma_{y,s}\end{pmatrix},
 \qquad
 A_s=\begin{pmatrix}\gamma_{x,s}&-b\\ b&\gamma_{y,s}\end{pmatrix},
 \qquad b=\texttt{magnetic}.
\]

Thus \(F-A_sv\) is exactly the deterministic force in the stated SDE. The magnetic term is antisymmetric and does no work:

\[
 v^T\begin{pmatrix}0&b\\-b&0\end{pmatrix}v=0.
\]

The position distribution is normalized on the full square. Since every coefficient is independent of \(y\), a stationary solution is uniform in \(y\); below, densities are the corresponding \(x\)-marginals, normalized by
\(\int_0^{2\pi}\rho(x)\,dx=1\).

## 2. Contact generator

Use a column-vector convention for contact populations. The dimensionless generator \(Q\) is the generator on fast time \(t/m\); the physical contact generator is \(Q/m\).

For two contacts \(s\in\{+1,-1\}\),

\[
 q_{s,s}=-\kappa,\qquad q_{-s,s}=\kappa,
 \qquad \kappa=\texttt{switch_rate}.
\]

For the cyclic contacts \(s\in\{-1,0,+1\}\), labels are taken modulo three and

\[
 q_{s+1,s}=\kappa(1+c),\qquad
 q_{s-1,s}=\kappa(1-c),\qquad
 q_{s,s}=-2\kappa,
\]

where \(c=\texttt{valve_cycle}\). The stationary contact probabilities are

\[
 \pi_s=\tfrac12 \quad\text{(two contacts)},\qquad
 \pi_s=\tfrac13 \quad\text{(three contacts)}.
\]

The directed bias changes currents around the cycle but not these stationary probabilities. Contact jumps are independent of position, velocity, and Wiener increments and do not create a jump term in particle energy or calorimetry.

## 3. Finite-mass stationary equation

Let \(p_s(x,y,v)\) be the stationary phase-space density while contact \(s\) is active. The stationary forward equation is

\[
0=-v_x\partial_xp_s-v_y\partial_yp_s
 -\frac1m\nabla_v\!\cdot[(F-A_sv)p_s]
 +\frac1{m^2}\sum_{i=x,y}\gamma_{i,s}T_s(x)\partial_{v_i}^2p_s
 +\frac1m\sum_rq_{s r}p_r.
\]

The normalization is
\(\sum_s\int_{[0,2\pi)^2}\int_{\mathbb R^2}p_s\,dv\,dx\,dy=1\).
The same equation, with \(F=0\), \(C=0\), and all other matched settings retained, defines the background preparation.

## 4. Entropy-rate identity at finite mass

For a deterministic detector weight \(w(x)\), convert the Stratonovich heat record to Itô form. Since \(dx=v_xdt\) has no Wiener differential, the only correction is the velocity derivative of the noise integrand:

\[
 -\frac{\sqrt{2\gamma_{i,s}T_s}\,v_i}{T_s}\circ dW_i
 =-\frac{\sqrt{2\gamma_{i,s}T_s}\,v_i}{T_s}\,dW_i
 -\frac{\gamma_{i,s}}m\,dt.
\]

Consequently the stationary weighted bath-entropy rate is

\[
 J_m[w]=
 \sum_s\int dx\,dy\,dv\;w(x)p_s(x,y,v)
 \sum_{i=x,y}\gamma_{i,s}
 \left(\frac{v_i^2}{T_s(x)}-\frac1m\right).
 \tag{1}
\]

This sign is consistent with equilibrium: for one uniform bath,
\(\langle v_i^2\rangle=T/m\) and its mean entropy rate is zero. The magnetic field contributes no direct power, and a valve transition contributes no calorimeter increment.

For the requested observable, let \(w=1\) unless \texttt{detector_phase} is present, in which case

\[
 w(x)=\frac{1+\cos(kx-\phi)}2,
 \qquad \phi=\texttt{detector_phase}.
\]

Let \(R_m=\sum_s\int w(x)p_s\,dx\,dy\,dv\) in the driven preparation, and let \(B_m=J_m^{\rm background}[1]\). The prediction is

\[
 \boxed{\mathcal E=\lim_{m\downarrow0}
 \left[J_m^{\rm driven}[w]-R_mB_m\right]}. \tag{2}
\]

Stationarity is imposed separately before each measurement and before the subtraction. In the unweighted case \(R_m=1\) exactly.

## 5. Fast velocity/contact problem

Set \(u=\sqrt m\,v\) and use fast time \(\tau=t/m\). At fixed \(x\), the fast process has velocity/contact generator

\[
 \mathcal L_0 f_s(u)=
 -(A_su)\cdot\nabla_uf_s
 +\sum_i\gamma_{i,s}T_s(x)\partial_{u_i}^2f_s
 +\sum_r q_{r s}f_r.
\]

The last expression is in the forward/density orientation; for observables it is the equivalent contact jump operator. The important point is that \(Q\) and velocity relaxation both survive at leading order because the physical valve rate is \(\kappa/m\), not \(\kappa\).

Define joint fast moments

\[
 M_{p,n,s}(x)=\int u_x^pu_y^n\,\varphi_s(x,u)\,du,
\]

where \(\varphi_s\) is the leading or correction density in the expansion below. The linear moment operator is

\[
 (\mathcal A M)_{p,n,s}=
 \sum_rq_{sr}M_{p,n,r}
 -(p\gamma_{x,s}+n\gamma_{y,s})M_{p,n,s}
 +pbM_{p-1,n+1,s}-nbM_{p+1,n-1,s}.
 \tag{3}
\]

At leading order, odd moments vanish and the even moments obey

\[
 (\mathcal A M^{(0)})_{p,n,s}
 =-p(p-1)\gamma_{x,s}T_sM^{(0)}_{p-2,n,s}
  -n(n-1)\gamma_{y,s}T_sM^{(0)}_{p,n-2,s}.
 \tag{4}
\]

The zeroth moment is

\[
 M^{(0)}_{0,0,s}(x)=\pi_s\rho(x).
\]

Equations (3)-(4), through degree four, are sufficient for the order needed in the entropy rate. They retain anisotropic drag, magnetic mixing of \(u_x\) and \(u_y\), and the non-equilibrium correlations caused by a rapidly switching set of different temperatures.

## 6. Small-mass spatial equation

The stationary density expansion has the form

\[
 \varphi=\varphi^{(0)}+\sqrt m\,\varphi^{(1)}+m\varphi^{(2)}+\cdots.
\]

At order \(\sqrt m\), the first odd moments solve

\[
 (\mathcal A M^{(1)})_{p,n,s}
 =-pF_xM^{(0)}_{p-1,n,s}-nF_yM^{(0)}_{p,n-1,s}
 +\partial_xM^{(0)}_{p+1,n,s},
 \tag{5}
\]

with terms that do not exist at a given degree omitted. In particular, the total \(x\)-current is

\[
 j_x(x)=\sum_sM^{(1)}_{1,0,s}(x).
\]

The zeroth-moment solvability condition is \(\partial_xj_x=0\). Therefore \(\rho\) is found from the periodic stationary equation

\[
 \partial_xj_x=0,
 \qquad
 \int_0^{2\pi}\rho(x)\,dx=1.
 \tag{6}
\]

In this apparatus the coefficients are spatially constant apart from the common factor \(h(x)\). The current can consequently be represented as

\[
 j_x=V_x\rho-D_x\partial_x[h(x)\rho],
 \tag{7}
\]

where \(V_x\) is the force-induced effective drift and \(D_x\) is the effective \(x\)-diffusion coefficient. Both are obtained from the finite linear systems (3)-(5), and depend on \(\gamma,\rho_d,b,\kappa\), the contact temperatures \(a_s\), and (for the cyclic apparatus) \(c,D\). Equation (6), rather than an assumed uniform \(x\)-density, is needed when force or temperature contrast is present. The \(y\)-marginal remains uniform.

For a detector, the leading residence is

\[
 R_0=\int_0^{2\pi}w(x)\rho(x)\,dx.
\]

## 7. Regularization of the entropy rate

Using \(v_i^2=u_i^2/m\) in (1) gives

\[
 J_m[w]=\frac1m\int_0^{2\pi}w(x)H_m(x)\,dx,
\]

where

\[
 H_m(x)=\sum_{s,i}\gamma_{i,s}
 \left(\frac{M_{2e_i,s}(x)}{T_s(x)}-M_{0,0,s}(x)\right).
 \tag{8}
\]

The leading fast contact problem can have a nonzero entropy production when the contact temperatures differ, even though the valve itself does no particle work. Because every \(T_s(x)\) contains the same factor \(h(x)\), the leading entropy coefficient per unit stationary residence is independent of \(x\): the local leading term is a common constant times the local position density. It therefore appears in the driven experiment as the same divergent baseline multiplied by \(R_m\), and in the background as the same baseline \(B_m\). This is precisely why the order in (2) matters.

To obtain the finite remainder, solve the second-order moment equations. For a generic moment they have the form

\[
 (\mathcal A M^{(2)})_{p,n,s}
 =-p(p-1)\gamma_{x,s}T_sM^{(2)}_{p-2,n,s}
  -n(n-1)\gamma_{y,s}T_sM^{(2)}_{p,n-2,s}
  -pF_xM^{(1)}_{p-1,n,s}
  -nF_yM^{(1)}_{p,n-1,s}
  +\partial_xM^{(1)}_{p+1,n,s}.
 \tag{9}
\]

The degree-two cases of (9), with degree-three moments from (5) and degree-four leading moments from (4), give the finite \(O(1)\) part of (8). Zeroth-moment correction terms proportional to the common leading baseline must be retained conceptually in the residence and then cancel through \(R_mB_m\); they need not be assigned an arbitrary density correction when computing the regularized difference.

The numerical construction implied by the derivation is therefore: solve (4) for leading even moments; solve (5) and its required degree-three counterpart; solve (6) for \(\rho\); solve (9) for the second-moment correction; evaluate (1) as the regularized driven-minus-background combination. The same construction applies to the three-contact case after replacing \(Q,\Gamma_s,T_s\) by their cyclic definitions.

## 8. Calibration and friction identification

The calibration file contains 192 records and uses only the original two-contact preparation. Every record has

\[
 B=0,\qquad b=0,
\]

so both contacts are dynamically identical: switching labels can be marginalized out. The common friction is the only unknown. With \(c_i\) denoting the predicted unweighted excess for calibration input \(i\) at unit friction, the scaling of the reduced Langevin equation and entropy production is

\[
 y_i(\gamma)=\frac{c_i}{\gamma}.
 \tag{10}
\]

This scaling does not assume that the switch rate is fitted: in this calibration it drops out because the two contacts have the same temperature and drag. The Gaussian measurement model gives the weighted least-squares estimate

\[
 \widehat a=\frac{\sum_i c_i y_i/\sigma_i^2}
                    {\sum_i c_i^2/\sigma_i^2},
 \qquad
 \widehat\gamma=\frac1{\widehat a},
 \tag{11}
\]

with the result restricted to the allowed interval \([0.7,1.6]\) if necessary. Evaluating the supplied starter equations at unit friction gives the audit value

\[
 \widehat\gamma\approx1.09936,
\]

and a reduced calibration residual sum of squares of approximately \(0.956\) (using the supplied \(\sigma\) values), consistent with the stated noise level. This is an audit check on identifiability, not a modification of the public inputs or starter.

## 9. Assumptions that must remain explicit

1. The mass limit is taken only after stationary measurement and background subtraction; replacing it by a direct \(m=0\) SDE changes the observable.
2. The control \(\kappa=\texttt{switch_rate}\) is held fixed, so the physical valve rates are \(O(1/m)\).
3. Contact jumps preserve \(x,v\), add no particle energy, and add no particle entropy record.
4. The magnetic field is included in the velocity moment coupling but not in the power balance.
5. The external force is constant and can supply mechanical work as the particle winds around the periodic square.
6. Reservoir-maintenance heat and empty-valve operating entropy are excluded; only the particle heat records in (1) are used.
7. Detector weighting is applied at the local heat-transfer position and does not alter the stationary dynamics.
