# Derivation of the rod-current response

## 1. Apparatus assumptions

Let `rho = N/L` be the physical center density, let `ell` denote the
input `length`, and let `chi` denote `contrast`.  The two rod lengths are

\[
    \ell_- = \ell(1-\chi),\qquad
    \ell_+ = \ell(1+\chi).
\]

There are equal numbers of the two lengths, so the length per rod in the
thermodynamic limit is

\[
    \bar\ell = \frac{\ell_-+\ell_+}{2}=\ell.
\]

The two velocity marks are independent and symmetric, `+v` and `-v`, and
elastic equal-mass collisions only exchange those marks.  Consequently the
mean current is zero.  The unknown speed is a common multiplicative factor
for every long-time rate.

The input domain is admissible because its largest mean occupied fraction is
`rho*ell = 0.6*1.2 = 0.72 < 1`.  The contrast changes the two local rod
lengths but not their thermodynamic mean.

## 2. Free-coordinate reduction

Index rods in their fixed cyclic order and unwrap the ring.  If `a_i` is the
left edge of rod `i`, define

\[
    S_i=\sum_{j<i}\ell_j,\qquad y_i=a_i-S_i.
\]

Non-overlap gives

\[
    y_{i+1}-y_i=a_{i+1}-a_i-\ell_i\geq 0.
\]

At a collision, the two adjacent `y` coordinates coincide; because the
collision exchanges equal-mass velocities, the dynamics in `y` is the usual
one-dimensional hard-point dynamics.  Equivalently, the velocity marks can be
viewed as freely crossing ballistic trajectories with slopes `+v` and `-v`.

The total free circumference is

\[
    L_{\rm f}=L-\sum_i\ell_i.
\]

Thus the density of free points is

\[
    c=\frac{N}{L_{\rm f}}
      =\frac{\rho}{1-\rho\bar\ell}
      =\frac{\rho}{1-\rho\ell}.
\]

Uniform non-overlapping center configurations become uniform gap
configurations in the free coordinate.  Their local thermodynamic limit is a
stationary Poisson point process of density `c`, independent of the velocity
marks.

The center of rod `i` is

\[
    x_i=y_i+S_i+\frac{\ell_i}{2}.
\]

Therefore the physical origin is not simply a fixed point in `y`: when the
material index advances by one rod, the free-coordinate boundary shifts by
the excluded length of that rod.  In the thermodynamic rate, the ordered
length sequence self-averages to `bar ell = ell`; the contrast does not enter
the leading response.

## 3. Scaled cumulant generating function

Write `h` for `counting_field`, and let `s >= 0` be the auxiliary saddle
parameter for `|h|`.  The symmetric ballistic point process contributes the
Skellam-type activity

\[
    \Psi(s)=v c(\cosh s-1).
\]

The physical-origin boundary has to be displaced by the mean excluded length
per crossed rod.  The corresponding self-consistency equation is

\[
    |h|=s+c\bar\ell\sinh s.
\]

The left side is strictly increasing in `s`, so there is one nonnegative
solution for every finite field in the stated domain.  Substitution gives

\[
\boxed{
    \psi(h;\rho,\ell,\chi,v)
      =v c(\cosh s-1)
      =2vc\sinh^2\!\left(\frac{s}{2}\right),
}\]

where

\[
    c=\frac{\rho}{1-\rho\ell},\qquad
    |h|=s+\frac{\rho\ell}{1-\rho\ell}\sinh s.
\]

This is even in `h`, as required by the `+v/-v` symmetry.  It also gives
`psi(0)=0`.  The counting field is dimensionless, while `v*c` has units of
inverse time.

For zero contrast this is the exact equal-length generating function.  For
the equal-proportion mixture, the same thermodynamic expression applies
under the apparatus limit: only the mean excluded length enters the rate.
This is also the assumption tested by the mixture variance calibration.

## 4. Mean and variance readouts

The mean readout is the first derivative at zero field:

\[
    m=\psi'(0)=0.
\]

For the variance readout, differentiate the implicit field relation at
`s=0`:

\[
    \left.\frac{ds}{dh}\right|_{h=0}
       =\frac{1}{1+c\ell}=1-\rho\ell.
\]

Since `psi(s)=vc(cosh(s)-1)`, the variance growth rate is

\[
\begin{aligned}
    \sigma_J^2
      &=\psi''(0)
        =\frac{vc}{(1+c\ell)^2} \\
      &=\boxed{v\rho(1-\rho\ell)}.
\end{aligned}
\]

It is independent of `counting_field` and, at this leading thermodynamic
order, independent of `contrast`.  The field is therefore ignored for both
`mean` and `variance` inputs.

## 5. Speed calibration

For each calibration record `r`, define the dimensionless response `g_r` by

\[
g_r=
\begin{cases}
0, & \text{statistic = mean},\\
\rho_r(1-\rho_r\ell_r), & \text{statistic = variance},\\
c_r(\cosh s_r-1), & \text{statistic = scgf},
\end{cases}
\]

with `c_r` and `s_r` obtained from the equations above.  The observation
model is

\[
    y_r=v g_r+\epsilon_r,
    \qquad \epsilon_r\sim N(0,\sigma_r^2).
\]

The Gaussian weighted least-squares estimate, restricted to the physical
interval `[0.8,1.3]`, is

\[
    \widehat v
      =\operatorname{clip}_{[0.8,1.3]}
        \left(
        \frac{\sum_r g_r y_r/\sigma_r^2}
             {\sum_r g_r^2/\sigma_r^2}
        \right).
\]

Applying this to `data/calibration.json` gives

\[
    \widehat v=1.11996\ldots,
\]

consistent with the underlying common speed `v=1.12`.  The fitted speed is
then multiplied by the dimensionless response for each prediction, with the
original experiment order preserved.

## 6. Assumptions used by the derivation

1. The thermodynamic limit is taken before the long-time limit, so boundary
   effects from the ring disappear.
2. Equal-mass elastic collisions permit the free-crossing representation;
   rod lengths remain attached to the ordered physical rods.
3. The uniform non-overlap preparation supplies the stationary free-point
   process used by the renewal/Skellam calculation.
4. The exact equal proportions make the mean rod length deterministic in the
   thermodynamic limit.  Length-order fluctuations and the contrast do not
   contribute to the leading rates used here.
5. Calibration errors are independent Gaussian observations with the stated
   standard deviations, and one speed is shared by all preparations.
