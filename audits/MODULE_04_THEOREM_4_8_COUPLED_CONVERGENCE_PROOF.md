# Theorem 4.8 — Independent Proof Audit

**Result:** Accepted for the explicitly stated coupled polar model.
**Scope:** Finite-horizon trajectory convergence on a disk.
**Not established:** Uniform-in-time convergence or arbitrary coupled vector fields.

## Statement

Let \(z=R-r\in[0,R]\), let \(v(\theta)=c+a\sin\theta\), and assume \(c>|a|\). Let \(\beta,\Omega\in\mathbb R\). The projected and filtered systems are
\[
\dot z_P=-v(\theta_P)\ (z_P>0),\quad
\dot z_P=0\ (z_P=0),\quad
\dot\theta_P=\Omega+\beta z_P,
\]
\[
\dot z_k=-\min\{v(\theta_k),kz_k\},\quad
\dot\theta_k=\Omega+\beta z_k,
\]
with common initial condition \((z_0,\theta_0)\), \(z_0\in[0,R)\). Define
\[
\lambda=\sqrt{|a\beta|},\qquad
\Phi_\lambda(T)=
\begin{cases}\sinh(\lambda T)/\lambda,&\lambda>0,\\T,&\lambda=0.\end{cases}
\]
Then
\[
\sup_{t\le T}|z_k-z_P|
\le \frac{c+|a|}{k}\cosh(\lambda T),
\]
\[
\sup_{t\le T}|\theta_k-\theta_P|
\le \frac{|\beta|(c+|a|)}{k}\Phi_\lambda(T),
\]
and
\[
\sup_{t\le T}\|x_k-x_P\|
\le \frac{c+|a|}{k}
\left(\cosh(\lambda T)+R|\beta|\Phi_\lambda(T)\right).
\]

## Audit of the proof

### 1. The comparison filter

Set \(v_P(t)=v(\theta_P(t))\), and solve
\[
\dot y=-\min\{v_P(t),ky\},\qquad y(0)=z_0.
\]
Because \(0<v_P(t)\le v_{max}:=c+|a|\), the projected clearance \(p=z_P\) satisfies
\[
0\le y-p\le v_{max}/k.
\]
Before \(p\) reaches zero, \(y'\ge p'\), so \(y-p\ge0\). At any point where \(y-p\ge v_{max}/k\), one has \(ky\ge v_{max}\ge v_P\), hence \(y'=p'\); the difference cannot cross this threshold upward. After \(p=0\), \(y\) is nonincreasing and nonnegative. This proves the bound across both phases.

### 2. Comparing the actual filter to the comparison filter

For \(g(z,v)=-\min\{v,kz\}\), monotonicity in \(z\) and 1-Lipschitz continuity in \(v\) imply
\[
D^+|z_k-y|\le |v(\theta_k)-v(\theta_P)|
\le |a|\,|\theta_k-\theta_P|.
\]
Integration gives
\[
|z_k(t)-y(t)|\le |a|\int_0^t|\theta_k-\theta_P|\,ds.
\]
Combining with Step 1 yields
\[
E(t):=|z_k-z_P|
\le v_{max}/k+|a|\int_0^t Q(s)\,ds.
\]

### 3. Closing the feedback loop

The angular equations give
\[
Q(t):=|\theta_k-\theta_P|
\le |\beta|\int_0^t E(s)\,ds.
\]
Thus
\[
E(t)\le A+|a\beta|\int_0^t(t-s)E(s)\,ds,
\qquad A=v_{max}/k.
\]
The associated Volterra comparison equation has solution \(A\cosh(\lambda t)\), yielding
\[
E(t)\le A\cosh(\lambda t),\qquad
Q(t)\le |\beta|A\Phi_\lambda(t).
\]

### 4. Returning to Cartesian coordinates

Since \(r=R-z\in[0,R]\), the polar chord inequality gives
\[
\|r_ke(\theta_k)-r_Pe(\theta_P)\|
\le |r_k-r_P|+R|\theta_k-\theta_P|
=E+RQ.
\]
This proves the stated planar trajectory bound.

## Assumption and scope checks

- \(c>|a|\) guarantees a strictly positive, uniformly bounded radial speed.
- The angular lift is well-defined by the scalar ODE; no modulo-\(2\pi\) discontinuity is introduced in the proof.
- The comparison constant is independent of \(k\), so the result is genuinely \(O(1/k)\) for each fixed \(T\).
- The estimate grows with \(T\) when \(|a\beta|>0\); it does not imply uniform-in-time convergence.
- The proof depends on the special structure \(v(\theta)=c+a\sin\theta\) and \(\dot\theta=\Omega+\beta z\). It must not be cited as a theorem for general Lipschitz coupled systems without a new argument.

**Audit conclusion:** Theorem 4.8 is supported for the model and assumptions above. The finite-horizon claim is valid; infinite-horizon and general-domain claims remain unproved.
