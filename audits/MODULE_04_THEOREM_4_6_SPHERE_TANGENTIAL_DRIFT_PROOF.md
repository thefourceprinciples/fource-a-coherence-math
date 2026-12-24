# Theorem 4.6 Audit: Spherical Boundary with Uniform Rotational Tangential Drift

## Claim

For the disk \(S=\{x\in\mathbb R^2:\|x\|\le R\}\), barrier \(h(x)=R-\|x\|\), and nominal vector field
\[
f(x)=c\frac{x}{\|x\|}+\omega Jx,\qquad
J=\begin{pmatrix}0&-1\\1&0\end{pmatrix},
\]
with \(R,c,k>0\), \(\omega\in\mathbb R\), and nonzero safe initial state, the Euclidean CBF-QP trajectory and PDS trajectory satisfy
\[
\|x_k(t)-x_P(t)\|\le \frac{c}{ek}\quad(t\ge0).
\]

## Verification

Let \(r=\|x\|\), \(n=x/r\), and \(z=R-r\). Then \(n^TJx=0\), \(\nabla h=-n\), and the CBF inequality becomes \(n^Tu\le kz\). The nominal radial and tangential components are orthogonal. Euclidean projection onto the CBF half-space therefore clips only the radial component:
\[
\dot x_k=\min(c,kz)n+\omega Jx.
\]
In polar coordinates this gives
\[
\dot r_k=\min(c,k(R-r_k)),\qquad\dot\theta_k=\omega.
\]
The PDS projects the outward radial component away at \(r=R\), while preserving the tangential component, so its polar dynamics are
\[
\dot r_P=c\ (r_P<R),\quad \dot r_P=0\ (r_P=R),\quad\dot\theta_P=\omega.
\]
Both systems have the same angular coordinate. Their radial clearances satisfy the scalar equations of Theorem 4.4, so
\[
|r_k-r_P|=|z_k-z_P|\le c/(ek).
\]
Equal angular coordinates imply \(\|x_k-x_P\|=|r_k-r_P|\), proving the claimed estimate.

## Assumptions and limitations

- The boundary is a circle in \(\mathbb R^2\), the nominal radial speed is constant, and the tangential field is the rigid rotation \(\omega Jx\).
- The proof depends on orthogonal radial/tangential decomposition and identical angular evolution. It does not cover arbitrary tangential drift, state-dependent angular speed, coupled dynamics, or general curved boundaries.
- \(x_0\ne0\); the barrier and radial field are undefined/nonsmooth at the origin. The radial velocity is nonnegative, so trajectories starting at nonzero radius do not reach the origin.
- The result is an analytic special-case proof. No repository-wide test-suite or CI success is asserted.
