# Theorem 4.7 Audit: State-Dependent Angular Velocity on a Disk

## Statement under review

For the disk \(S=\{x:\|x\|\le R\}\), barrier \(h=R-\|x\|\), and field
\[
f(x)=c x/\|x\|+\omega(x)Jx,
\]
assume \(c>0\), \(x_0\ne0\), and \(\omega\) is \(L\)-Lipschitz on the closed annulus \(r_0\le\|x\|\le R\), where \(r_0=\|x_0\|\). The proposed estimate is
\[
\sup_{0\le t\le T}\|x_k(t)-x_P(t)\|
\le \frac{c}{ek}e^{LRT}.
\]

## Proof audit

1. **Radial reduction.** The tangential field \(\omega(x)Jx\) is orthogonal to \(x\). Since \(\nabla h=-x/\|x\|\), the CBF half-space constrains only the radial component. The QP clips the constant outward radial speed \(c\) to \(\min(c,k(R-r))\). The PDS follows the same radial motion until the boundary and then has zero radial velocity. Theorem 4.4 therefore supplies \(|r_k-r_P|\le\delta=c/(ek)\) for all time.
2. **Invariant annulus.** Both radial velocities are nonnegative. Hence \(r_i(t)\ge r_0>0\), and both trajectories remain in the annulus where the Lipschitz hypothesis holds.
3. **Angular coupling.** Continuous polar angle lifts with equal initial angle satisfy \(\dot\theta_i=\omega(x_i)\). With \(q=|\theta_k-\theta_P|\), the Lipschitz assumption and \(\|x_k-x_P\|\le |r_k-r_P|+Rq\) give \(q'\le L(\delta+Rq)\) almost everywhere.
4. **Gronwall.** Since \(q(0)=0\), \(q(t)\le(\delta/R)(e^{LRt}-1)\). Thus \(\|x_k-x_P\|\le\delta+Rq(t)\le\delta e^{LRt}\).

The stated finite-horizon estimate follows.

## Scope and verification boundary

- The result is for a disk in two dimensions, constant outward radial speed, Euclidean CBF-QP projection, and a scalar state-dependent angular velocity that is Lipschitz on the invariant annulus.
- The bound is finite-horizon. For \(L>0\), it does not imply a uniform-in-time error bound.
- This does not cover arbitrary tangential fields, coupled radial dynamics, non-Lipschitz angular laws, or general curved boundaries.
- The origin is excluded.
- This is an analytic proof review; no repository-wide tests or CI success are asserted.
