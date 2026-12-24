# Module 4 Research Note: Coupled Radial–Tangential Dynamics

**Status:** Research model and proof obligations; not a theorem.
**Scope:** Disk domain, polar coordinates, strictly outward radial drift, smooth state coupling.

## 1. Why the previous reduction fails

Theorems 4.4–4.7 exploit a radial law that is independent of the angular state, or a tangential law whose effect can be controlled after the radial comparison. The next model makes the feedback bidirectional:

- angular position changes the nominal radial speed;
- radial clearance changes the angular speed.

Consequently, the filtered and projected trajectories need not share an angular coordinate, and their radial equations are driven by different inputs.

## 2. A minimal genuinely coupled model

Let the safe set be the disk
\[
S=\{x\in\mathbb R^2:\|x\|\le R\},\qquad z=R-r,\quad x=r(\cos\theta,\sin\theta).
\]
Take constants \(c>|a|>0\), \(\Omega\in\mathbb R\), and \(\beta\ne0\), and define
\[
f(r,\theta)=-(c+a\sin\theta)\,e_r
              +r(\Omega+\beta(R-r))\,e_\theta.
\]
Here \(e_r=(\cos\theta,\sin\theta)\) and \(e_\theta=(-\sin\theta,\cos\theta)\). The sign convention makes the radial drift strictly inward; replace \(f\) by its outward counterpart if using the barrier convention \(h=R-r\). To avoid ambiguity, the equations below are stated directly in clearance coordinates with a positive inward clearance speed \(v(\theta)=c+a\sin\theta\).

The projected dynamics are
\[
\dot z_P=-v(\theta_P)\quad(z_P>0),\qquad
\dot z_P=0\quad(z_P=0),
\qquad
\dot\theta_P=\Omega+\beta z_P.
\]
The high-gain CBF-filtered dynamics are
\[
\dot z_k=-\min\{v(\theta_k),kz_k\},\qquad
\dot\theta_k=\Omega+\beta z_k.
\]
Both start from the same \((z_0,\theta_0)\), with \(z_0\in[0,R)\). These equations define the comparison problem directly; they also fix the sign convention independently of a particular barrier implementation.

The coupling is genuine when \(a\beta\ne0\): angular phase changes the clearance speed, while clearance changes angular speed. The lower and upper outward-speed bounds are
\[
0<v_{min}:=c-|a|\le v(\theta)\le c+|a|=:v_{max}.
\]

## 3. What can be concluded immediately

1. The safe-set clearance remains nonnegative for the filtered system because \(\dot z_k\ge0\) at \(z_k=0\), and for the projected system by construction.
2. The scalar comparison from Theorem 4.4 cannot be copied verbatim: its input was the same constant \(c\), whereas here the two systems evaluate \(v\) at different angular states.
3. The angular mismatch obeys the exact identity
\[
\theta_k(t)-\theta_P(t)=\beta\int_0^t(z_k(s)-z_P(s))\,ds.
\]
4. The radial-input mismatch is bounded by
\[
|v(\theta_k)-v(\theta_P)|
\le |a|\,|\theta_k-\theta_P|,
\]
using the global Lipschitz bound for sine.

These identities expose the feedback loop but do not, by themselves, prove an \(O(1/k)\) trajectory estimate.

## 4. Candidate finite-horizon estimate and proof obligations

A plausible target is
\[
\sup_{0\le t\le T}
\bigl(|z_k(t)-z_P(t)|+R|\theta_k(t)-\theta_P(t)|\bigr)
\le \frac{C_T}{k},
\]
where \(C_T\) may depend on \(R,T,c,a,\beta,z_0\), but not on \(k\).

A valid proof must establish a robust scalar-filter estimate with *different, state-coupled inputs*, rather than insert the constant-input bound from Theorem 4.4. One route is to derive a differential inequality for the clearance error and phase error jointly, isolate the high-gain boundary-layer residual, and then apply Grönwall. The constants and all switching cases (before and after the projected trajectory reaches the boundary) must be explicit.

## 5. Counterexample target: no uniform-in-time estimate

Even if a finite-horizon \(C_T/k\) estimate holds, a uniform-in-time estimate is not automatic. The phase subsystem has feedback through \(\beta z\), and the radial-speed law depends on phase. A proof of an infinite-horizon bound would need additional structure (for example, a contraction or incremental-stability condition on the boundary angular dynamics). It is not justified by Lipschitz continuity alone.

A useful next test is to replace \(\Omega+\beta z\) by a smooth phase law \(b(\theta,z)\) whose boundary restriction \(b(\theta,0)\) has an expanding phase direction. Then determine whether an initial \(O(1/k)\) phase offset can grow to order one. This should be treated as a counterexample construction task, not as an established result.

## 6. Acceptance criteria for a theorem

A future theorem should state:
- the exact domain and barrier convention;
- regularity and uniform bounds for the coupled polar vector field;
- strict inward clearance speed, if required;
- the solution concept at the projected boundary;
- constants uniform in \(k\) on each fixed horizon;
- whether the result is finite-horizon or uniform-in-time;
- a separate argument for any infinite-horizon claim.

**Current conclusion:** the coupled model is well-posed as a research target, but no convergence theorem or counterexample is claimed in this note. The central unresolved task is the coupled-input comparison estimate.
