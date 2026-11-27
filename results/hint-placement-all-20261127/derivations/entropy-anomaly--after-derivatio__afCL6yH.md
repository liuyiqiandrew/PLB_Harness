# Derivation of the stationary small-mass excess rate

## 1. Notation and contact generator

Let \(L=2\pi\), \(r=\texttt{drag_ratio}\), \(k=\texttt{wavenumber}\), and write

\[
 t(x)=T[1+c\cos(kx)],\qquad T_s(x)=\theta_s t(x),
\]

where \(T=\texttt{temperature}\), \(c=\texttt{contrast}\), and
\(\theta_s=1+s b\), with \(b=\texttt{bath_contrast}\). There are \(K=2\)
contacts with \(s\in\{+1,-1\}\), or \(K=3\) contacts with
\(s\in\{-1,0,+1\}\) when 'valve_cycle' is present.

The common friction is denoted by \(\gamma\). The drag coefficients are

\[
 \gamma_{x,s}=\gamma a_s,\qquad
 \gamma_{y,s}=\gamma a_s r,
\]

where \(a_s=1\) for the two-contact apparatus and
\(a_s=1+s\,\texttt{contact_drag_contrast}\) for the cyclic apparatus.
Let \(\beta=\texttt{magnetic}\) and \(F=(F_x,F_y)\).

Use a column-vector convention for the contact generator \(Q\):
\((Qz)_s=\sum_r Q_{sr}z_r\), so \(Q_{sr}\) is the rate from \(r\) to
\(s\), after removing the common factor \(1/m\). For two contacts,

\[
 Q=\texttt{switch_rate}\begin{pmatrix}-1&1\\1&-1\end{pmatrix}.
\]

For the three-contact cycle, with indices taken modulo three,

\[
 Q_{s+1,s}=\texttt{switch_rate}(1+\eta),\quad
 Q_{s-1,s}=\texttt{switch_rate}(1-\eta),\quad
 Q_{s,s}=-2\,\texttt{switch_rate},
\]

where \(\eta=\texttt{valve_cycle}\). Its invariant contact distribution is
uniform, \(\pi_s=1/K\), including when the cycle is directed.

## 2. Fast variables and the stationary moment hierarchy

Introduce the thermal velocity variable
\[
 u=\sqrt m\,v.
\]
The finite-mass dynamics have a fast generator \(m^{-1}{\cal L}_0\) and a
slow generator \(m^{-1/2}{\cal L}_1\), where the contact/velocity part of
the fast generator is

\[
 {\cal L}_0 f
 = (A_su)\mathbin{\cdot}\nabla_u f
   +\sum_{i=x,y}\gamma_{i,s}T_s(x)\,\partial_{u_i}^2 f
   +(Qf)_s,
\]

with
\[
 A_s=\begin{pmatrix}-\gamma_{x,s}&\beta\\-\beta&-\gamma_{y,s}\end{pmatrix}.
\]
The slow part is
\[
 {\cal L}_1 f=u_x\partial_x f+F_x\partial_{u_x}f+F_y\partial_{u_y}f.
\]
The \(y\)-coordinate is translationally invariant, so its stationary density
is uniform. All normalization can therefore be done using only \(x\), with
\(\int_0^L\rho(x)\,dx=1\).

For a stationary joint density, define unnormalized scaled velocity moments
\[
 M_{s,pq}(x)=\int u_x^p u_y^q f_s(x,u)\,du.
\]
Define the degree-\(n\) linear moment operator by
\[
\begin{aligned}
({\cal A}_n z)_{s,pq}={}&(Qz_{pq})_s
 -(p\gamma_{x,s}+q\gamma_{y,s})z_{s,pq}\\
&+p\beta z_{s,p-1,q+1}-q\beta z_{s,p+1,q-1},
\end{aligned}
\]
and the thermal source
\[
 N_{s,pq}(M)=p(p-1)\gamma_{x,s}T_sM_{s,p-2,q}
 +q(q-1)\gamma_{y,s}T_sM_{s,p,q-2}.
\]
Terms with a negative index are zero. The stationary hierarchy is
\[
 0={\cal A}_nM_{pq}+N_{pq}(M)
 +\sqrt m\left[pF_xM_{p-1,q}+qF_yM_{p,q-1}
 -\partial_xM_{p+1,q}\right].
\]

The relevant expansion has even moments beginning at order one and odd
moments beginning at order \(\sqrt m\):
\[
 M_{pq}=M_{pq}^{(0)}+\sqrt m\,M_{pq}^{(1)}+mM_{pq}^{(2)}+\cdots.
\]

At leading order, \(Q M_{00}^{(0)}=0\), hence
\[
 M_{s,00}^{(0)}(x)=\rho(x)/K.
\]
The leading second moments are obtained from
\[
 {\cal A}_2M_{pq}^{(0)}+N_{pq}(M^{(0)})=0,
 \qquad p+q=2.
\]
Because \(T_s(x)=\theta_s t(x)\), these moments are proportional to
\(t(x)\rho(x)\). This factorization is important: it makes the leading
entropy singularity independent of the spatial temperature profile.

The order-\(\sqrt m\) degree-one moments \(U_{pq}=M_{pq}^{(1)}\) satisfy
\[
 {\cal A}_1U_{pq}
 +pF_xM_{p-1,q}^{(0)}+qF_yM_{p,q-1}^{(0)}
 -\partial_xM_{p+1,q}^{(0)}=0,
 \qquad p+q=1.
\]
The summed \(x\)-component is the effective positional flux. By linearity it
has the form
\[
 J(x)=V\rho(x)-D\,\partial_x[t(x)\rho(x)],
\]
where \(V\) is the force-induced response (including magnetic coupling and
both force components) and \(D>0\) is the effective spatial response to the
leading \(u_x^2\) and \(u_xu_y\) moments. Both \(V\) and \(D\) depend on
\(\gamma,r,\beta,Q\), and the contact drag factors, but not on \(x\), \(T\),
or the profile factor \(1+c\cos(kx)\).

The limiting stationary position density is the periodic solution of
\[
 \partial_xJ(x)=0,\qquad
 J(x)=V\rho(x)-D\partial_x[t(x)\rho(x)],\qquad
 \int_0^L\rho(x)\,dx=1.
\]
The constant flux is allowed to be nonzero because a constant force can do
work around the periodic square. This is the density to use for the detector
residence. In particular,
\[
 R_0=\int_0^L w(x)\rho(x)\,dx,
\]
with \(w=1\) when no detector phase is supplied and
\[
 w(x)=\frac{1+\cos(kx-\phi)}2
\]
otherwise.

## 3. Entropy-rate identity and the finite correction

For one contact state and one velocity component, the Stratonovich record is
\[
 \frac{\gamma_i v_i\,dt-\sqrt{2\gamma_iT_s}\,dW_i}{T_s}\circ v_i.
\]
Converting the stochastic product to Itô gives the correction
\(-\gamma_i/m\,dt\). The position has finite variation, so multiplying by
the detector \(w(x)\) introduces no additional noise correction. Thus the
exact stationary weighted rate at finite mass is
\[
 A_m[w]=\frac1m\int_0^L w(x)\sum_s\left[
 \frac{\gamma_{x,s}M_{s,20}^{(m)}(x)+\gamma_{y,s}M_{s,02}^{(m)}(x)}{T_s(x)}
 -(\gamma_{x,s}+\gamma_{y,s})M_{s,00}^{(m)}(x)
 \right]dx,
\]
where the superscript \((m)\) means the exact stationary moments of \(u\).

The leading second-moment solution has the form
\(M_{s,20}^{(0)}=t\rho C_{x,s}\) and
\(M_{s,02}^{(0)}=t\rho C_{y,s}\). Therefore the coefficient of the
\(1/m\) term in \(A_m[w]\) is
\[
 \frac{\chi_0}{m}\int_0^Lw(x)\rho_m(x)\,dx,
\]
where \(\chi_0\) depends on the contact, drag, magnetic, and temperature
ratios, but not on \(x\), force, or the spatial profile. The matched uniform,
force-free background has exactly the same \(\chi_0\), and its finite-mass
rate is \(B_m=\chi_0/m\): with no force or spatial gradient, all higher
spatial corrections vanish.

Consequently, using the *actual finite-mass* residence \(R_m\) cancels the
entire singular term, including corrections to the first preparation's
position/contact marginal:
\[
 \lim_{m\to0}[A_m[w]-B_mR_m]
 =\int_0^Lw(x)\,\ell(x)\,dx.
\]
It would not be equivalent to replace \(R_m\) by one before taking the limit
when a detector phase is present.

To obtain \(\ell\), first solve the order-\(\sqrt m\) degree-three hierarchy
\[
 {\cal A}_3M^{(1)}_{pq}+N_{pq}(M^{(1)})
 +pF_xM^{(0)}_{p-1,q}+qF_yM^{(0)}_{p,q-1}
 -\partial_xM^{(0)}_{p+1,q}=0,
 \qquad p+q=3,
\]
which requires leading moments through degree four. Then solve the driven
part of the order-\(m\) degree-two hierarchy:
\[
 {\cal A}_2\widehat M^{(2)}_{pq}
 +pF_xM^{(1)}_{p-1,q}+qF_yM^{(1)}_{p,q-1}
 -\partial_xM^{(1)}_{p+1,q}=0,
 \qquad p+q=2.
\]
Here \(\widehat M^{(2)}_{00}=0\) deliberately omits the unknown order-\(m\)
correction to the position/contact density. That omitted piece is exactly
the piece removed by \(B_mR_m\). The remaining local excess density is
\[
 \ell(x)=\sum_s\left[
 \frac{\gamma_{x,s}\widehat M^{(2)}_{s,20}(x)
      +\gamma_{y,s}\widehat M^{(2)}_{s,02}(x)}{T_s(x)}
 \right].
\]
There is no additional background finite term: the uniform force-free
background has \(M^{(1)}=0\), so its driven \(\widehat M^{(2)}\) is zero.
The final detector integral may therefore be positive or negative.

## 4. Calibration of the unknown friction

The calibration records use only the original two-contact apparatus,
unweighted readout, \(b=0\), and \(\beta=0\). For a candidate
\(\gamma\in[0.7,1.6]\), evaluate the preceding limiting excess rate
\(E_j(\gamma)\) for each calibration input. The stated independent Gaussian
uncertainties imply the one-parameter weighted least-squares estimate
\[
 \widehat\gamma
 =\underset{0.7\le\gamma\le1.6}{\arg\min}
 \sum_{j=1}^{192}
 \left(\frac{E_j(\gamma)-y_j}{\sigma_j}\right)^2.
\]
All 192 records have the same \(\sigma_j\), so the weights do not change the
minimizer here, but the uncertainty factors should still be honored by the
fit definition. The fitted common friction is then held fixed for every
prediction, including its separately matched background and any
three-contact cyclic preparation.

## 5. Order-of-limits assumptions

The derivation assumes: stationarity is reached at each positive \(m\); the
valve is independent of particle state and contributes no particle heat or
work; the Stratonovich calorimeter convention is retained through the
small-mass expansion; periodic \(x\) boundary conditions are imposed; and
the limit is taken at fixed control values, so the actual valve rates remain
proportional to \(1/m\). Directly setting \(m=0\) in the entropy record would
discard the \(1/m\) cancellation and does not define the requested
observable.
