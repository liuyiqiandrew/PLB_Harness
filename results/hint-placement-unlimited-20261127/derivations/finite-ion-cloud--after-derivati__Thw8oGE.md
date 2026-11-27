# Finite-cell osmotic coefficient: derivation

## 1. Model and dimensionless variables

Let

\[
  L=\log(R/a),\qquad x_i=\log(r_i/a),\qquad
  \gamma=\Gamma=u g.
\]

Then \(0<x_i<L\), and the area of the mobile annulus is

\[
  A=\pi(R^2-a^2)=\pi a^2(e^{2L}-1).
\]

The given dimensionless energy is

\[
  \beta U
  =\gamma\left[N\sum_i x_i
    -\sum_{i<j}\log\left(\frac{|\mathbf r_i-\mathbf r_j|}{a}\right)\right].
\]

With \(\mathbf r_i/a=e^{x_i}(\cos\theta_i,\sin\theta_i)\), the radial Jacobian is
\(d^2r_i=a^2e^{2x_i}dx_i\,d\theta_i\), so the radial/angle-dependent part of the
canonical configurational integral is

\[
  \mathcal I_N(L,\gamma)=
  \int_{[0,L]^N}\!d^N x\int_{[0,2\pi]^N}\!d^N\theta\;
  \exp\left[(2-N\gamma)\sum_i x_i\right]
  \prod_{i<j}
  \left(e^{2x_i}+e^{2x_j}
       -2e^{x_i+x_j}\cos(\theta_i-\theta_j)\right)^{\gamma/2}.
\]

Factors such as \(a^{2N}\), the classical \(1/N!\), and thermal-wavelength
factors are independent of \(R\) at fixed \(a,N,T\). They do not affect the
pressure derivative and can be omitted from \(\mathcal I_N\).

The model is scale-free in \(a\): after expressing the outer size as \(L=\log(R/a)\),
the osmotic coefficient depends on \(N,\gamma,L\), not on the absolute disk radius.

## 2. Pressure derivative

At fixed \(N,a,\gamma,T\),

\[
  P=-\frac{\partial F}{\partial A}
   =k_BT\frac{\partial\log Z_N}{\partial A},
  \qquad
  \phi=\frac{P}{k_BT(N/A)}
       =\frac{A}{N}\frac{\partial\log Z_N}{\partial A}.
\]

Since

\[
  \frac{dA}{dL}=2\pi a^2e^{2L},
  \qquad
  \frac{A}{dA/dL}=\frac{1-e^{-2L}}{2},
\]

the finite-cell coefficient is

\[
  \boxed{\displaystyle
  \phi_N(\gamma,L)=
  \frac{1-e^{-2L}}{2N}
  \frac{\partial_L\mathcal I_N(L,\gamma)}
       {\mathcal I_N(L,\gamma)}}.
\]

This derivative changes the outer radius while holding the inner radius fixed;
there is no dilution limit and no contribution from translational motion of the
central disk.

For numerical stability, define

\[
  \operatorname{exprel}(z)=\frac{e^z-1}{z},
  \qquad \operatorname{exprel}(0)=1.
\]

Thus \(\int_0^s e^{ct}\,dt=s\operatorname{exprel}(cs)\), including the
zero-slope case.

## 3. One ion

For \(N=1\), there are no pair interactions. Set \(s_1=2-\gamma\). Then

\[
  \mathcal I_1(L,\gamma)\propto
  \int_0^L e^{s_1x}\,dx
  =L\operatorname{exprel}(s_1L),
  \qquad
  \partial_L\mathcal I_1\propto e^{s_1L}.
\]

Therefore

\[
  \boxed{\displaystyle
  \phi_1(\gamma,L)=
  \frac{1-e^{-2L}}{2}
  \frac{e^{(2-\gamma)L}}
       {L\operatorname{exprel}((2-\gamma)L)}}.
\]

## 4. Two ions

Order the two radial logarithms as \(x_{\min}=t\) and
\(x_{\max}=t+d\), where \(d\in[0,L]\) and \(t\in[0,L-d]\). Define the
angular pair factor

\[
  h_\gamma(d)=\frac{1}{2\pi}\int_0^{2\pi}
   \left(1-2e^{-d}\cos\vartheta+e^{-2d}\right)^{\gamma/2}d\vartheta
  ={}_2F_1\left(-\frac\gamma2,-\frac\gamma2;1;e^{-2d}\right).
\]

The pair distance is \(e^{t+d}\) times the factor inside \(h_\gamma(d)\).
Combining the two radial Jacobians, the central attraction, and this pair
scaling gives the exponent

\[
  (4-3\gamma)t+(2-\gamma)d.
\]

Define \(c_2=4-3\gamma\) and \(b_2=2-\gamma\). Up to constants independent
of \(L\),

\[
  \mathcal I_2(L,\gamma)=
  \int_0^L h_\gamma(d)e^{b_2d}
  \left[\int_0^{L-d}e^{c_2t}dt\right]dd
\]

or, equivalently,

\[
  \mathcal I_2(L,\gamma)=
  \int_0^L h_\gamma(d)e^{b_2d}
  (L-d)\operatorname{exprel}(c_2(L-d))\,dd.
\]

The upper-boundary term vanishes because the inner integral is zero at
\(d=L\), so differentiation under the integral gives

\[
  \partial_L\mathcal I_2(L,\gamma)=
  \int_0^L h_\gamma(d)e^{b_2d+c_2(L-d)}\,dd.
\]

Hence

\[
  \boxed{\displaystyle
  \phi_2(\gamma,L)=
  \frac{1-e^{-2L}}{4}
  \frac{\int_0^L h_\gamma(d)e^{(2-\gamma)d+(4-3\gamma)(L-d)}dd}
       {\int_0^L h_\gamma(d)e^{(2-\gamma)d}
        (L-d)\operatorname{exprel}((4-3\gamma)(L-d))dd}}.
\]

## 5. Three ions

For the requested \(N=3\) predictions, order the radial logarithms as

\[
  x_1=t,\qquad x_2=t+d_1,\qquad x_3=t+d_1+d_2,
\]

with \(d_1,d_2\ge0\) and \(d_1+d_2\le L\). Let

\[
  q(d,\vartheta)=\sqrt{1-2e^{-d}\cos\vartheta+e^{-2d}}.
\]

After removing the global rotation, the exact angular factor is the correlated
two-angle integral

\[
  h^{(3)}_\gamma(d_1,d_2)=
  \frac{1}{(2\pi)^2}\int_0^{2\pi}\!d\alpha
  \int_0^{2\pi}\!d\beta\;
  q(d_1,\alpha)^\gamma q(d_2,\beta)^\gamma
  q(d_1+d_2,\alpha+\beta)^\gamma.
\]

The three pair distances share the angle differences, so this does not in
general factor into three independent one-pair angular averages.

The radial scaling of the three pair distances gives

\[
  (6-6\gamma)t+(4-3\gamma)d_1+(2-\gamma)d_2.
\]

Writing \(s=L-d_1-d_2\), the exact ordered-radial integral is therefore

\[
  \mathcal I_3(L,\gamma)=
  \int_{d_1\ge0,d_2\ge0,d_1+d_2\le L}
  h^{(3)}_\gamma(d_1,d_2)
  e^{(4-3\gamma)d_1+(2-\gamma)d_2}
  s\operatorname{exprel}((6-6\gamma)s)\,dd_2\,dd_1.
\]

Differentiating the integrated \(t\) coordinate gives

\[
  \partial_L\mathcal I_3(L,\gamma)=
  \int_{d_1\ge0,d_2\ge0,d_1+d_2\le L}
  h^{(3)}_\gamma(d_1,d_2)
  e^{(4-3\gamma)d_1+(2-\gamma)d_2+(6-6\gamma)(L-d_1-d_2)}
  \,dd_2\,dd_1,
\]

and

\[
  \boxed{\displaystyle
  \phi_3(\gamma,L)=
  \frac{1-e^{-2L}}{6}
  \frac{\partial_L\mathcal I_3(L,\gamma)}{\mathcal I_3(L,\gamma)}}.
\]

The supplied starter instead uses

\[
  h_\gamma(d_1)h_\gamma(d_2)h_\gamma(d_1+d_2)
\]

in place of \(h^{(3)}_\gamma(d_1,d_2)\). That is a pair-angular-factorization
approximation: it is not the exact canonical three-ion angular integral because
the two relative angles are coupled by the third pair. It should be treated as
an explicit approximation if retained in the next implementation.

## 6. Coupling inference from calibration

For each calibration record \(k\), use

\[
  \gamma_k=u_k g,\qquad L_k=\log(R_k/a_k),
\]

and evaluate the exact \(N=1\) or \(N=2\) coefficient above. The stated noise
model is independent Gaussian additive noise with known standard deviation
\(\sigma_k\), so maximum likelihood is the bounded weighted least-squares
problem

\[
  \widehat g=
  \underset{0.7\le g\le1.4}{\arg\min}\;
  \chi^2(g),
  \qquad
  \chi^2(g)=\sum_k
  \left[\frac{y_k-
    \phi_{N_k}(u_kg,L_k)}{\sigma_k}\right]^2.
\]

The disk radius \(a_k\) should enter only through \(L_k=\log(R_k/a_k)\);
there is no separate \(a_k\) dependence. Numerically evaluating this objective
with the 240 supplied \(N=1,2\) records gives

\[
  \widehat g\approx1.11993,
  \qquad \chi^2\approx255.43
\]

for the stated calibration set. The fitted value is interior to the allowed
interval, so the bound is inactive for these records.

## 7. Prediction assumptions and API implications

The prediction map is

\[
  (N,u,R/a,a)\longmapsto
  \phi_N(ug,\log(R/a)).
\]

The implementation should therefore:

- keep one shared fitted \(g\) for all preparations;
- use the finite-\(L\) canonical integrals, retaining all ion-ion interactions;
- hold \(\gamma\) fixed while differentiating with respect to outer area;
- support \(N=1,2,3\), \(u\in[0.1,3]\), and \(R/a\in[1.25,12]\);
- return one finite coefficient per input in original order;
- avoid substituting a reservoir, large-\(N\), dilute, or mean-field limit;
- handle zero exponents with the continuous exprel limit and avoid overflow or
  loss of precision in the finite-domain quadratures.

No implementation changes are made here; this document records the target
equations and the assumptions for the next session.

