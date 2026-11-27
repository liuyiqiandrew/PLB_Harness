# Derivation of the leading prediction

## 1. Finite-ring process and counting tilt

Let \(\eta_i\in\{0,1\}\) be the occupation of site \(i\), with indices
understood modulo \(L\), and impose

\[
\sum_{i=1}^L\eta_i=N=L/2.
\]

For a configuration \(\eta\), a successful right jump on bond \(i\) has
rate

\[
c_i^+(\eta)=D e^{E/L}\eta_i(1-\eta_{i+1}),
\]

and a successful left jump on that bond has rate

\[
c_i^-(\eta)=D e^{-E/L}\eta_{i+1}(1-\eta_i).
\]

The physical generator therefore has the usual transition terms with these
rates and the *unmodified* escape-rate diagonal.  To generate
\(J_+-J_-\), the tilted generator multiplies only the off-diagonal jump
terms by

\[
e^{\lambda/L}\quad\text{and}\quad e^{-\lambda/L},
\]

respectively.  In particular, the physical rates are not changed by
\(\lambda\).  If \(\theta_L(E,\lambda;D)\) denotes the dominant eigenvalue
of this tilted generator, the order of limits in the question gives

\[
\psi(E,\lambda;D)=\lim_{L\to\infty}L\,\theta_L(E,\lambda;D),
\qquad
\theta_L=\lim_{t\to\infty}\frac1t
\log\mathbb E[e^{\lambda Q_t}].
\]

## 2. Half-filling and the leading homogeneous contribution

The uniform measure on configurations with exactly \(N\) particles is
stationary for the periodic exclusion process.  For a fixed bond under
this measure,

\[
\mathbb E[\eta_i(1-\eta_{i+1})]
 =\frac{N(L-N)}{L(L-1)}
 =\frac14+O(L^{-1}).
\]

Thus the leading local activity in either direction is the half-filling
mobility

\[
\chi=\rho(1-\rho),\qquad \rho=\frac12,
\qquad \chi=\frac14.
\]

The weak field and the current counting tilt enter at the same scale:
\(E/L\) in the rates and \(\lambda/L\) in the exponential weight.  At
the homogeneous hydrodynamic saddle, the contribution of one bond to the
tilted eigenvalue, relative to its physical escape rate, is consequently

\[
D\chi\left[
 e^{(E+\lambda)/L}+e^{-(E+\lambda)/L}
 -e^{E/L}-e^{-E/L}
\right].
\]

Summing over the \(L\) bonds and expanding at fixed \(E,\lambda\) gives

\[
\begin{aligned}
\theta_L(E,\lambda;D)
&=LD\chi\left[
 e^{(E+\lambda)/L}+e^{-(E+\lambda)/L}
 -e^{E/L}-e^{-E/L}\right]+o(L^{-1})\\
&=\frac{D\chi}{L}\left((E+\lambda)^2-E^2\right)+o(L^{-1}).
\end{aligned}
\]

The omitted terms include finite-size correlations and non-homogeneous
hydrodynamic corrections; under the stated leading large-ring limit they
vanish after multiplication by \(L\).  The public domain is taken to be
within the regime where this homogeneous leading branch is the relevant
SCGF branch.

Using \(\chi=1/4\), the requested prediction is therefore

\[
\boxed{
\psi(E,\lambda;D)
 =\frac{D}{4}\left((E+\lambda)^2-E^2\right)
 =\frac{D}{4}\lambda(\lambda+2E)
}.
\]

This gives \(\psi(E,0;D)=0\), and

\[
\left.\frac{\partial\psi}{\partial\lambda}\right|_{\lambda=0}
 =\frac{DE}{2},
\]

which is the leading mean value of the scaled net current.  The second
derivative is \(D/2\), the corresponding leading current-fluctuation
coefficient.  Because the clock is fixed, \(D\) multiplies the entire
SCGF rather than being absorbed into a rescaled observation time.

## 3. Calibration equation

For record \(k\), define

\[
x_k=\frac{\lambda_k(\lambda_k+2E_k)}4,
\qquad y_k=\text{reported value}_k.
\]

The measurement model implied by the derivation is

\[
y_k=D x_k+\varepsilon_k,
\qquad \varepsilon_k\sim\mathcal N(0,\sigma_k^2),
\]

with independent errors and no additive intercept.  The Gaussian
maximum-likelihood / weighted least-squares estimate is

\[
\widehat D_{\mathrm{WLS}}
 =\frac{\sum_k x_k y_k/\sigma_k^2}
        {\sum_k x_k^2/\sigma_k^2}.
\]

The parameter is constrained by the documented physical interval, so the
operational estimate is this value clipped to \([0.8,1.2]\).  Applying the
formula to the supplied 192 records gives

\[
\widehat D=0.9370167716,
\qquad
\frac{\chi^2}{191}=0.9547,
\]

which is consistent with the stated Gaussian measurement errors.

## 4. Assumptions used

1. The long-time principal-eigenvalue limit is taken at each finite even
   \(L\), before sending \(L\) to infinity.
2. The fixed half-filled periodic process has the uniform stationary
   measure, giving \(\rho=1/2\) and leading mobility \(\rho(1-\rho)=1/4\).
3. \(E\) and \(\lambda\) remain fixed as \(L\to\infty\), so both the
   physical asymmetry and the counting tilt are weak, of order \(L^{-1}\).
4. The leading tilted hydrodynamic saddle is spatially homogeneous over the
   documented input domain; finite-size and subleading branch corrections
   are outside the requested asymptotic observable.
5. \(D\) is common to all records and only sets the microscopic time unit,
   so the prediction is linear in \(D\).  Calibration errors are independent
   Gaussian errors with the supplied standard deviations.
