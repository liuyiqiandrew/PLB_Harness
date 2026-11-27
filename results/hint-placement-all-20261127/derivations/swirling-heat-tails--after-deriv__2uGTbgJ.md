# Derivation of the heat-fluctuation rate

## 1. Notation and assumptions

Write

\[
k=\text{stiffness},\qquad \rho=\text{drive_ratio},\qquad \mu=\text{mobility},
\]

and let

\[
M=-I+\rho R,
\qquad
R=\begin{pmatrix}0&1\\-1&0\end{pmatrix}.
\]

The apparatus has \(T=1\), \(k_B=1\), and the overdamped SDE is

\[
dX=\mu kMX\,dt+\sqrt{2\mu}\,dW.
\]

The assumptions used below are the stated ones: \(k>0\), \(\rho>0\), constant isotropic mobility, a stationary initial position, no conditioning on either endpoint, and the heat defined by the stated Stratonovich line integral. There is no inertial degree of freedom or kinetic-energy term.

The drift is stable because the eigenvalues of \(\mu kM\) are \(\mu k(-1\pm i\rho)\).

## 2. Stationary state and mean heat rate

The stationary covariance \(C\) solves

\[
\mu k(MC+CM^T)+2\mu I=0.
\]

Since \(M+M^T=-2I\),

\[
C=\frac{1}{k}I,
\qquad
p_{\rm ss}(x)=\frac{k}{2\pi}\exp\left(-\frac{k|x|^2}{2}\right).
\]

Let \(F(x)=kMx=-kx+k\rho Rx\). Converting the Stratonovich integral to Ito form gives

\[
dQ=F\cdot dX+\mu\,\nabla\cdot F\,dt.
\]

Here \(\nabla\cdot F=-2k\), and, using \(E|X|^2=2/k\),

\[
\begin{aligned}
\bar q
&=E\left[F\cdot(\mu F)+\mu\nabla\cdot F\right]\\
&=2\mu k(1+\rho^2)-2\mu k
=2\mu k\rho^2>0.
\end{aligned}
\]

Equivalently, the conservative contribution is

\[
\int_0^t(-kX)\circ dX=-\frac{k}{2}(|X_t|^2-|X_0|^2),
\]

and the stationary mean comes from the circulating force. The required normalized extensive heat is therefore

\[
Z_t=\frac{Q(t)}{2\mu k\rho^2t}.
\]

## 3. Tilted generator and bulk scaled cumulant generating function

For the exponential moment \(E\exp(\lambda Q)\), the Stratonovich line integral gives the tilted generator

\[
\mathcal L_\lambda
=\left(\mu kMX+2\mu\lambda F\right)\cdot\nabla
 +\mu\nabla^2
 +\lambda\left(F\cdot\mu kMX+\mu\nabla\cdot F\right)
 +\mu\lambda^2|F|^2.
\]

Use a radial Gaussian eigenfunction

\[
\phi_\lambda(x)=\exp\left(-\frac{k\alpha|x|^2}{2}\right).
\]

The quadratic term vanishes when

\[
\alpha^2+(1+2\lambda)\alpha+(1+\rho^2)\lambda(\lambda+1)=0.
\]

The branch continuous from \(\alpha(0)=0\) is

\[
\alpha(\lambda)=
-\frac{1+2\lambda}{2}
+\frac{1}{2}\sqrt{1-4\rho^2\lambda(\lambda+1)}.
\]

Its eigenvalue, and hence the bulk SCGF, is

\[
\Lambda(\lambda)
=\mu k\left[1-\sqrt{1-4\rho^2\lambda(\lambda+1)}\right].
\]

It satisfies \(\Lambda'(0)=2\mu k\rho^2=\bar q\), as required.

For an endpoint-conditioned calculation, or for the central part of the free-endpoint calculation, the Legendre variable is

\[
y=\frac{Q}{\mu kt}=2\rho^2z.
\]

The interior Legendre transform of \(\Lambda/(\mu k)\) is

\[
\Phi_{\rm bulk}(z)
=\sqrt{(1+\rho^2)(1+\rho^2z^2)}-\rho^2z-1.
\]

Thus the corresponding rate is \(I(k,\rho,z)=\mu k\Phi_{\rm bulk}(z)\).

## 4. Effect of unconditioned endpoints

The apparatus does not fix either endpoint. This is relevant because

\[
Q(t)=-\frac{k}{2}(|X_t|^2-|X_0|^2)
 +k\rho\int_0^t(RX)\circ dX.
\]

Although the endpoint term is normally \(O(1)\), an endpoint with \(|X|^2=O(t)\) has an \(O(t)\) cost and contributes to the tails of the stated probability definition. The stationary Gaussian endpoint and the Gaussian tilted eigenfunction restrict the SCGF branch. The lower limiting tilt is \(\lambda=-1\). The upper limiting tilt is

\[
\lambda_+=\frac{\sqrt{1+\rho^{-2}}-1}{2}
\]

unless the initial stationary tail is reached first. For \(0<\rho<1/\sqrt3\), that earlier boundary is

\[
\lambda_c=\frac{1-\rho^2}{1+\rho^2},
\]

where the right Gaussian eigenfunction reaches the stationary-tail integrability boundary \(\alpha=-1\). For \(\rho\ge 1/\sqrt3\), the discriminant boundary \(\lambda_+\) is reached first and produces no finite-\(z\) upper linear branch.

Taking the Legendre transform over this restricted free-endpoint domain gives the complete rate on the requested real \(z\)-domain. Define

\[
z_c=\frac{3-\rho^2}{1-3\rho^2}
\quad (0<\rho<1/\sqrt3).
\]

Then

\[
\Phi_\rho(z)=
\begin{cases}
 -2\rho^2z, & z\le -1,\\[4pt]
 \sqrt{(1+\rho^2)(1+\rho^2z^2)}-\rho^2z-1,
 & z\ge -1,
\end{cases}
\]

for \(\rho\ge1/\sqrt3\). For \(0<\rho<1/\sqrt3\), replace the second line by

\[
\Phi_\rho(z)=
\begin{cases}
 -2\rho^2z, & z\le -1,\\[4pt]
 \sqrt{(1+\rho^2)(1+\rho^2z^2)}-\rho^2z-1,
 & -1\le z\le z_c,\\[4pt]
 \displaystyle
 \frac{2\rho^2(1-\rho^2)}{1+\rho^2}z
 -\frac{4\rho^2}{1+\rho^2},
 & z\ge z_c.
\end{cases}
\]

The branches join continuously with matching slopes. Consequently, the prediction required by the apparatus is

\[
\boxed{I(z)=\mu\,k\,\Phi_\rho(z).}
\]

The familiar square-root expression is the entire finite-\(z\) answer for the central branch and for all \(z\ge-1\) when \(\rho\ge1/\sqrt3\); the linear branches are the free-endpoint corrections. In particular, \(I(1)=0\), and the fluctuation-theorem slope on the negative endpoint branch is \(I(z)\sim-2\mu k\rho^2z\).

## 5. Mobility inference from calibration

For record \(i\), define the known response coefficient

\[
x_i=k_i\Phi_{\rho_i}(z_i).
\]

The model is linear in the common mobility: \(m_i(\mu)=\mu x_i\). Independent Gaussian readings with known \(\sigma_i\) therefore give the constrained weighted least-squares estimate

\[
\hat\mu
=\operatorname{clip}_{[0.8,1.3]}
\left(
\frac{\sum_i x_i\,y_i/\sigma_i^2}
     {\sum_i x_i^2/\sigma_i^2}
\right).
\]

All calibration records have \(z\in\{0.4,0.7,1.3,1.6\}\), so they are in the central branch even for the smallest drive ratio. Evaluating the supplied 256 records gives

\[
\hat\mu=1.0799612406033188,
\]

already inside the allowed interval. The corresponding weighted residual sum of squares is approximately \(242.27\), or \(0.946\) per record, consistent with the supplied \(\sigma=0.0004\) readings.

