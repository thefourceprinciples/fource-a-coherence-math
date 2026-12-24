# Theorem 4.9 — Independent Proof Audit

## Result under review

Theorem 4.9 in \`curriculum/module_04_boundaries_dynamics.md\` establishes a finite-horizon \(O(1/k)\) trajectory estimate for a disk with polar nominal field
\[
f(r,\theta)=v(\theta)e_r+r\,b(\theta,z)e_\theta,\qquad z=R-r,
\]
where \(v\) is positive, bounded, and Lipschitz, and \(b\) is globally Lipschitz in angle and clearance.

The claimed estimate is
\[
\sup_{0\le t\le T}\|x_k(t)-x_P(t)\|
\le \frac{\max\{1,R\}v_{\max}}{k}e^{(L_v+L_b)T}.
\]

## Proof audit

### 1. CBF-QP reduction

For \(h=R-r\), \(\nabla h=-e_r\). The constraint \(\nabla h^\top u\ge-kh\) is equivalent to \(e_r^\top u\le kz\). Euclidean projection clips only the radial component of \(f\), because its tangential component is orthogonal to \(e_r\). Since \(v(\theta)>0\), the filtered radial speed is \(\min(v(\theta),kz)\). Thus the displayed polar dynamics are correct.

The PDS follows the nominal field in the interior and removes its outward normal component at the boundary. Its clearance dynamics are \(\dot z_P=-v(\theta_P)\) for positive clearance and zero at zero clearance. The tangential angular law is \(b(\theta_P,z_P)\), including at the boundary.

### 2. Reference-clearance lag

The auxiliary scalar system
\[
\dot y=-\min(v(\theta_P(t)),ky),\quad y(0)=z_0
\]
is compared with \(p=z_P\). The ordering \(y\ge p\) is invariant because, whenever \(p>0\), the filtered derivative is no smaller than \(-v(\theta_P)=\dot p\). If \(y-p\ge v_{\max}/k\), then \(ky\ge v_{\max}\ge v(\theta_P)\), so \(\dot y=\dot p\) while \(p>0\). If \(p=0\), then \(y\) is nonincreasing and nonnegative. These facts establish
\[
0\le y-p\le v_{\max}/k.
\]

### 3. Perturbation estimate for the actual filtered clearance

The map \(g(z,q)=-\min(q,kz)\) is nonincreasing in \(z\) and 1-Lipschitz in \(q\). Scalar contraction under an additive input perturbation therefore gives
\[
|z_k(t)-y(t)|\le\int_0^t|v(\theta_k(s))-v(\theta_P(s))|\,ds
\le L_v\int_0^tQ(s)\,ds.
\]
Combining with the reference-clearance lag yields
\[
E(t)\le v_{\max}/k+L_v\int_0^tQ(s)\,ds.
\]
This is the key step that uses the fact that radial speed depends on angle but not on clearance. A clearance-dependent radial speed would alter the monotonicity structure and is deliberately excluded.

### 4. Angular perturbation and Grönwall

The common angular law and its \(\ell^1\)-Lipschitz bound imply
\[
Q(t)\le L_b\int_0^t(E(s)+Q(s))\,ds.
\]
For \(U=E+Q\), addition gives
\[
U(t)\le v_{\max}/k+(L_v+L_b)\int_0^tU(s)\,ds.
\]
Grönwall yields \(U(t)\le(v_{\max}/k)e^{(L_v+L_b)t}\).

### 5. Cartesian distance

Both radii are in \([0,R]\). The decomposition into radial and angular displacement gives
\[
\|x_k-x_P\|\le |r_k-r_P|+R|\theta_k-\theta_P|
=E+RQ\le\max(1,R)U.
\]
The stated bound follows.

## Findings

- **Proof status:** The comparison-filter and Grönwall argument supports the stated estimate under the written assumptions.
- **Rate:** Explicit finite-horizon \(O(1/k)\).
- **Dependencies:** Positive bounded radial speed; radial speed independent of clearance; global Lipschitz constants for \(v\) and \(b\); Euclidean CBF-QP; disk geometry; nonzero radius.
- **Not established:** Uniform-in-time convergence; clearance-dependent radial speed; general domains; arbitrary vector fields; a repository-wide numerical or test-suite verification.
- **Recommended next mathematical frontier:** Permit clearance dependence in \(v(\theta,z)\) only after identifying a structural condition that preserves a one-sided comparison or contraction estimate. Mere Lipschitz continuity in clearance is not, by itself, enough to reuse the proof above.

## Verification record

This is a mathematical proof audit of the displayed derivation. It is not a claim that a symbolic checker, numerical experiment, or repository-wide test suite has independently executed or passed.
