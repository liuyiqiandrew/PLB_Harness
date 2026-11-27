# Rod-current derivation

## 1. Parameters and thermodynamic reduction

Write

\[
 \rho=\texttt{density},\qquad m=\texttt{length},\qquad
 \delta=\texttt{contrast},\qquad k=\texttt{counting\_field}.
\]

The two physical lengths are

\[
 \ell_-=m(1-\delta),\qquad \ell_+=m(1+\delta).
\]

Since the preparation has exactly one half of each length,

\[
 \overline{\ell}=\frac{\ell_-+\ell_+}{2}=m.
\]

The occupied fraction and the free fraction are therefore

\[
 \eta=\rho m,\qquad f=1-\eta.
\]

The stated input domain has \(\eta\leq 0.72<1\), so a nonzero free
interval remains.  The density in free (compressed) space is

\[
 c=\frac{\rho}{1-\rho m}=\frac{\rho}{f}.
\]

For the finite ring, the free circumference is
\(L_{\rm free}=L-\sum_i\ell_i\).  The exact half-and-half constraint gives
\(\sum_i\ell_i=Nm\), so this free density is already independent of the
contrast before taking the thermodynamic limit.

## 2. Collision/compression mapping

Order the rods cyclically and let \(a_i=x_i-\ell_i/2\) be the left end of
rod \(i\).  On an unwrapped segment define compressed coordinates

\[
 y_i=a_i-\sum_{j<i}\ell_j.
\]

The non-overlap inequalities become \(y_{i+1}\geq y_i\): the rods become
point particles on a ring of circumference \(L_{\rm free}\).  At an elastic
collision equal masses exchange velocities.  Consequently the compressed
point particles have the same collision rule as independent velocity marks
\(+v\) and \(-v\) whose order is exchanged at contact.  This is the usual
free-particle/ghost-particle representation of a one-dimensional equal-mass
gas.

A fixed physical origin is a cut in the compressed coordinate.  When a rod
crosses that cut, the compressed cut is displaced by that rod's length.  The
cyclic length order is uniformly random and the two lengths occur in equal
proportion.  Thus, at the leading rate in time, the displacement per counted
crossing is the self-averaging mean length \(m\).  Length fluctuations and
the choice of the local cut contribute only sublinear/boundary terms to the
current cumulant rate.  This is the mean-length closure used below.  It is
also the feature tested by the mixture variance records: the variance growth
has no resolvable dependence on \(\delta\).

## 3. SCGF saddle equation

Let

\[
 \Lambda(k)=\lim_{t\to\infty}\frac1t
 \log\mathbb E[\exp(kJ(t))]
\]

be the current SCGF.  Introduce a signed dimensionless saddle variable
\(s\).  In compressed space, the symmetric \(\pm v\) point gas contributes

\[
 \frac{\Lambda}{v}=c(\cosh s-1).
\]

The conjugate field for a physical crossing is the compressed-space field
plus the cut displacement, namely

\[
 k=s+m\frac{\partial}{\partial s}\left(\frac{\Lambda}{v}\right)
   =s+cm\sinh s. \tag{1}
\]

Equivalently, with

\[
 a=cm=\frac{\rho m}{1-\rho m},
\]

the unique real solution of

\[
 s+a\sinh s=k \tag{2}
\]

gives

\[
 \boxed{\Lambda(k)=vc\,[\cosh s(k)-1]}. \tag{3}
\]

Equation (2) is strictly monotone because \(1+a\cosh s>0\), so it is
well-defined for every field in the public domain.  Since the preparation is
invariant under reversing every velocity, \(\Lambda(k)=\Lambda(-k)\).  For
implementation it is therefore equivalent to solve (2) for \(|k|\) with
\(s\geq0\).

The contrast enters neither \(c\) nor \(a\): both use the preparation's
mean length \(m\).  Thus the same equations apply to the equal-length limit
and to the two-length mixtures in the prediction domain.

## 4. Requested readouts

The mean readout is the first SCGF derivative at zero.  Setting \(k=0\) in
(2) gives \(s=0\), hence

\[
 \boxed{\lim_{t\to\infty}\frac{\mathbb E[J(t)]}{t}
 =\Lambda'(0)=0}. \tag{4}
\]

For the variance, differentiate (2)--(3).  At zero,

\[
 \left.\frac{dk}{ds}\right|_{s=0}=1+a,qquad
 \left.\frac{d^2}{ds^2}\frac{\Lambda}{v}\right|_{s=0}=c.
\]

Therefore

\[
 \Lambda''(0)=\frac{vc}{(1+a)^2}
 =v\rho(1-\rho m), 
\]

so the variance readout is

\[
 \boxed{\lim_{t\to\infty}\frac{\operatorname{Var}J(t)}{t}
 =v\rho(1-\rho m)}. \tag{5}
\]

For `scgf`, use (2)--(3) at the supplied signed field.  For `mean` and
`variance`, the counting field is irrelevant; use (4) and (5), respectively.
All three outputs have units of inverse time because \(v\) is a speed and
\(c\) is an inverse length.

## 5. Speed fit from calibration

For each calibration record define the dimensionless response \(g_r\) by
setting \(v=1\) in (4), (5), or (3).  The observation model is

\[
 y_r=v g_r+\epsilon_r,
 \qquad \epsilon_r\sim N(0,\sigma_r^2),
\]

with a single speed shared by every record.  The weighted least-squares /
Gaussian maximum-likelihood estimate is

\[
 \widehat v=
 \frac{\sum_r g_r y_r/\sigma_r^2}
      {\sum_r g_r^2/\sigma_r^2}, \tag{6}
\]

restricted to the apparatus interval \([0.8,1.3]\) if the unconstrained
estimate leaves it.  Records with `mean` have \(g_r=0\) and contain no speed
information.  Applying (6) to the supplied calibration gives

\[
 \widehat v\simeq 1.11996,
\]

consistent with the intended common speed \(v\approx1.12\).

## Assumptions used

1. Equal masses and elastic collisions permit velocity exchange and the
   compressed point-particle mapping.
2. The initial velocity marks are independent, equiprobable, and independent
   of rod lengths, giving velocity-reversal symmetry and zero mean current.
3. The thermodynamic limit is taken before the long-time limit, eliminating
   finite-ring recurrences.
4. The uniformly randomized, exactly balanced length order is ergodic for the
   crossing sequence; its leading cut displacement is governed by the mean
   length.  No contrast-dependent term survives in the current rate under this
   preparation.
5. Calibration errors are independent Gaussians with the supplied known
   standard deviations, and the speed is common to calibration and prediction.
