# Theorem 4.5 — Spherical-Boundary Trajectory Bound: Proof Audit

## Result

For the punctured closed ball
\[
S=\{x\in\mathbb R^n:0<\|x\|\le R\},
\]
with clearance barrier \(h(x)=R-\|x\|\) and constant-speed radial outward nominal field
\[
f(x)=c\,x/\|x\|,\qquad c>0,
\]
the Euclidean CBF-QP with constraint
\[
\nabla h(x)^Tu\ge-kh(x)
\]
and the projected dynamical system, initialized at the same nonzero safe state, satisfy
\[
\|x_k(t)-x_P(t)\|\le c/(ek)
\qquad (t\ge0).
\]

## Derivation

Set \(r=\|x\|\), \(n=x/r\), and \(z=R-r\). The gradient is \(\nabla h=-n\). The CBF feasible set in velocity space is the half-space \(n^Tu\le kz\). Since the nominal velocity is \(cn\), its Euclidean projection is \(\min(c,kz)n\). Hence
\[
\dot z_k=-\min(c,kz_k)=\max(-c,-kz_k).
\]
The PDS follows the nominal radial flow until the boundary and then has zero radial velocity, giving \(z_P(t)=\max(z_0-ct,0)\).

The scalar pair is exactly the pair treated in Theorem 4.4, so
\[
|z_k-z_P|\le c/(ek).
\]
The angular direction is constant for both systems. Therefore Euclidean distance equals the absolute radial difference, proving the bound.

## Assumptions and verification boundary

- \(R>0\), \(c>0\), \(k>0\), and \(x_0\ne0\) with \(\|x_0\|\le R\).
- The field is radial and has constant magnitude; this is essential to the exact scalar reduction.
- The barrier is differentiable along the entire trajectory because a nonzero initial radius increases under the outward field. The origin, where \(R-\|x\|\) is not differentiable, is excluded.
- This establishes a curved-boundary special case only. It does not prove convergence for arbitrary smooth curved boundaries, tangential components, or general state-dependent fields.
- The proof is analytic. No numerical experiment or repository-wide test-suite result is claimed by this audit.
