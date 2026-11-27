# Derivation of the rod-current response

## 1. Notation and scope

Write

\[
\rho=\texttt{density},\qquad a=\texttt{length},\qquad
\delta=\texttt{contrast},\qquad h=\texttt{counting\_field}.
\]

The two physical lengths are

\[
\ell_- = a(1-\delta),\qquad \ell_+ = a(1+\delta).
\]

They occur in equal proportions, so the mean length is always

\[
\bar\ell=\frac{\ell_-+\ell_+}{2}=a.
\]

The requested current is the signed number of *center* crossings of a fixed
origin.  The common speed is denoted by \(v>0\).  The readouts are the
long-time mean, variance growth rate, and scaled cumulant generating function
(SCGF), all per unit time.

The response below is for the total center current, not a species-resolved
current.  A central consequence is that the length disorder enters through
the mean excluded length \(\bar\ell\); the contrast does not appear separately
in these total-current formulas.

## 2. Hard rods mapped to point particles

Order rods from left to right and let \(q_i\) be the left edge of rod \(i\),
with physical length \(\ell_i\).  Define the compressed coordinate

\[
y_i=q_i-\sum_{j<i}\ell_j.
\]

Then non-overlap becomes ordinary point-particle non-crossing:

\[
y_{i+1}-y_i\ge 0.
\]

At an equal-mass elastic collision, velocities exchange.  Equivalently, the
velocity marks pass through one another in the compressed coordinates.  Thus
the long-time crossing calculation can use independent \(+v/-v\) velocity
marks on a point gas, with the excluded-volume coordinate conversion retained
at the observation cut.

If the physical center density is \(\rho=N/L\), the compressed free length is

\[
L_{\rm free}=L-\sum_i\ell_i
\longrightarrow L(1-\rho\bar\ell),
\]

and hence the point-particle density is

\[
c=\frac{\rho}{1-\rho\bar\ell}.
\]

The stated input domain guarantees \(\rho\bar\ell<1\), so this coordinate
map is nonsingular.

The random cyclic order and the thermodynamic limit make the cumulative
length per crossed rod converge to \(\bar\ell\).  Since the observable counts
all centers with the same sign, no length-dependent counting charge remains;
the binary length distribution therefore affects the total-current closure
only through \(\bar\ell\).  This is why the mixture predictions use \(a\),
not \(a(1\pm\delta)\) separately.

## 3. Auxiliary point-current SCGF

For a point gas of density \(c\), the \(+v\) and \(-v\) marks cross a fixed cut
with rates \(cv/2\) each.  If \(s\) is the auxiliary dimensionless counting
field in compressed coordinates, its SCGF is

\[
g(s)=\frac{cv}{2}(e^s+e^{-s}-2)
     =vc(\cosh s-1).
\]

The associated tilted net point current is

\[
\frac{1}{v}g'(s)=c\sinh s.
\]

The field \(s\) is not the physical center-current field because moving the
observation cut through the compressed coordinate accumulates the excluded
length of the rods whose order index has crossed it.  The resulting
excluded-volume feedback is

\[
h=s+\bar\ell\,c\sinh s.
\]

For \(h\ge0\), this equation has one nonnegative solution because its left
side as a function of \(s\) has derivative

\[
1+\bar\ell c\cosh s>0.
\]

The physical SCGF is therefore

\[
\Psi(h;\rho,a,\delta,v)
 =vc\bigl(\cosh s-1\bigr),
\qquad
c=\frac{\rho}{1-\rho a},
\]

where \(s\ge0\) solves

\[
|h|=s+\frac{\rho a}{1-\rho a}\sinh s.
\]

Equivalently, \(2\sinh^2(s/2)=\cosh s-1\).  The absolute value is valid
because reversing all velocity marks maps \(J\mapsto-J\), so the SCGF is
even in the counting field.

The dimensions check: \(c\) has inverse-length units, \(v c\) has inverse-time
units, and \(h,s\) are dimensionless.

## 4. Mean and variance readouts

Velocity-reversal symmetry gives

\[
\boxed{\lim_{t\to\infty}\frac{\mathbb E[J(t)]}{t}=0.}
\]

For the variance, differentiate the implicit equation at \(h=0\).  Since
\(s(0)=0\),

\[
\left.\frac{ds}{dh}\right|_{0}
 =\frac{1}{1+c\bar\ell}.
\]

Using \(\Psi=vc(\cosh s-1)\),

\[
\Psi''(0)
 =vc\left(\left.\frac{ds}{dh}\right|_0\right)^2
 =\frac{vc}{(1+c\bar\ell)^2}
 =v\rho(1-\rho\bar\ell).
\]

Thus the requested variance response is

\[
\boxed{\lim_{t\to\infty}\frac{\operatorname{Var}J(t)}{t}
 =v\rho(1-\rho a).}
\]

The counting field is ignored for this statistic, as specified by the API.

## 5. Fitting the common speed

For each calibration record \(i\), define its response per unit speed

\[
b_i=
\begin{cases}
0,&\text{statistic}={\tt mean},\\[2pt]
\rho_i(1-\rho_i a_i),&\text{statistic}={\tt variance},\\[2pt]
c_i(\cosh s_i-1),&\text{statistic}={\tt scgf},
\end{cases}
\]

where \(c_i=\rho_i/(1-\rho_i a_i)\) and \(s_i\) solves the implicit equation
above using \(h_i=|\texttt{counting\_field}_i|\).  The model value is

\[
\widehat y_i(v)=v b_i.
\]

With independent Gaussian observations and known standard deviations
\(\sigma_i\), minimize

\[
\chi^2(v)=\sum_{i:b_i\ne0}
\left(\frac{v b_i-y_i}{\sigma_i}\right)^2.
\]

The unconstrained weighted least-squares estimate is

\[
\widehat v=
\frac{\sum_i b_i y_i/\sigma_i^2}
     {\sum_i b_i^2/\sigma_i^2},
\]

then clipped to the allowed interval \([0.8,1.3]\) if necessary.  Mean
records, if present, contain no speed information because their theoretical
value is exactly zero.

Applying this calculation to data/calibration.json gives

\[
\widehat v=1.1199586271,
\]

with the unrounded value \(1.12\) clearly supported by the data.  Using this
fit, the mean squared standardized residual over the nonzero calibration
records is approximately \(1.09\), consistent with the stated Gaussian noise
scale.

## 6. Modeling assumptions to preserve

1. Equal masses and elastic collisions permit the velocity-exchange/free-point
   mapping; no force or additional collision time is introduced.
2. Rod lengths stay attached to physical rods, but the random cyclic order is
   stationary and has mean length \(a\) in the thermodynamic limit.
3. The origin is independent of the preparation, so there is no boundary or
   tagged-rod correction.
4. The current is the total center current.  A current weighted by rod length
   would generally retain contrast-dependent terms.
5. The expectation in the SCGF is over the preparation before taking the
   logarithm, while the response closure uses the thermodynamic mean excluded
   length.  The supplied calibration contains mixture variance data but no
   mixture SCGF data; therefore it cannot independently identify a
   contrast-dependent higher-moment correction to a different polydisperse
   SCGF.  The equations above are the mean-length closure selected by the
   hard-rod mapping and by the observed contrast-insensitive variance.

