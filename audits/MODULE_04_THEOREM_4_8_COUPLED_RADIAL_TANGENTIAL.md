# Theorem 4.8 — Coupled Radial–Tangential Dynamics: Proof Audit

## Result

The theorem below gives a finite-horizon comparison for a disk when the outward radial speed depends on angle and the angular speed depends on radius. The two dependencies form a feedback loop. The rate remains O(1/k) on each fixed finite horizon, but the constant grows exponentially with the horizon under the stated Lipschitz estimate.

## Model and assumptions

Let S = {x in R^2 : ||x|| <= R}, h(x) = R - ||x||, and write e_r(theta) = (cos theta, sin theta), Jx for the counterclockwise quarter-turn. Consider

f(x) = v(theta) e_r(theta) + Omega(r) Jx,

where r = ||x||, theta is a continuous polar-angle lift, and v is periodic and A-Lipschitz while Omega is B-Lipschitz on the radial interval [r0,R]. Assume 0 < m <= v(theta) <= M, and the common initial state has radius r0 > 0.

The positive lower bound keeps the nominal radial drift outward. The punctured disk excludes the singularity of polar coordinates and the distance barrier at the origin.

## Polar dynamics

Writing z = R-r, the CBF-QP clips only the radial component, because Jx is orthogonal to e_r. Thus

z_k' = -min(v(theta_k), k z_k),
theta_k' = Omega(R-z_k).

The PDS has

z_P' = -v(theta_P) when z_P > 0, and z_P' = 0 when z_P = 0,
theta_P' = Omega(R-z_P).

Both radii are nondecreasing, so both trajectories remain in the annulus [r0,R].

## Comparison estimate

Set d(t)=|z_k(t)-z_P(t)| and q(t)=|theta_k(t)-theta_P(t)|. The scalar boundary-layer comparison gives

d(t) <= M/k + integral_0^t |v(theta_k(s))-v(theta_P(s))| ds.

Reason: whenever d > M/k, the filtered clearance cannot be in its unsaturated region k z_k < v(theta_k), since that would imply z_k < M/k and hence d < M/k. Outside that layer, both systems have the same form of radial motion, with discrepancy in their radial inputs bounded by the input difference; when the PDS is already on the boundary, the PDS clearance is stationary and the filtered clearance cannot increase the discrepancy. The inequality follows by the upper-Dini-derivative comparison, with the layer M/k as the additive threshold.

The angular equations and B-Lipschitz continuity of Omega imply, almost everywhere,

q'(t) <= B d(t).

A-Lipschitz continuity of v gives

d(t) <= M/k + A integral_0^t q(s) ds,
q(t) <= B integral_0^t d(s) ds.

For W=d+q, it follows that

W(t) <= M/k + (A+B) integral_0^t W(s) ds.

Gronwall therefore yields

W(t) <= (M/k) exp((A+B)t).

Finally, since both radii are at most R,

||x_k(t)-x_P(t)|| <= d(t) + R q(t)
                 <= (1+R)(M/k) exp((A+B)t).

This proves finite-horizon O(1/k) convergence for every fixed T, with an explicit (not optimized) constant.

## Scope and non-claims

- This is a disk-specific polar model with angle-dependent positive radial speed and radius-dependent scalar angular speed.
- The result is finite-horizon. The Gronwall factor does not yield a time-uniform O(1/k) estimate as T tends to infinity.
- The constant (1+R)M exp((A+B)T) is conservative and not claimed sharp.
- The result does not cover arbitrary vector fields, non-star-shaped domains, vanishing/reversing radial drive, nonsmooth couplings, or nonunique projected solutions.
- The proof is an analytical comparison argument. No repository-wide tests, numerical experiments, or CI success are claimed by this audit.

## Review point

The crucial boundary-layer estimate is d <= M/k + integral |v(theta_k)-v(theta_P)|. A reviewer should scrutinize its upper-Dini-derivative argument at the switching surface z_P=0 and at d=M/k. The theorem deliberately uses M/k rather than reusing the sharper constant-speed c/(e k) from Theorem 4.4.
