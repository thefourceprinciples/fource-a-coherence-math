# Module 4 Research Note: Coupled Radial–Tangential Dynamics

**Status:** Research model with a proved finite-horizon convergence theorem (Theorem 4.8); broader generalizations remain open.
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
f(r,\theta)=(c+a\sin\theta)\,e_r
              +r(\Omega+\beta(R-r))\,e_\theta.
\]
Here \\(e_r=(\\cos\\theta,\\sin\\theta)\\) and \\(e_\\theta=(-\\sin\\theta,\\cos\\theta)\\). The radial drift is strictly outward, with speed \\(v(\\theta)=c+a\\sin\\theta\\). Thus clearance \\(z=R-r\\) decreases until the projected trajectory reaches the boundary; the CBF filter caps that outward speed at \\(kz\\).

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

## 4. Theorem 4.8 — finite-horizon convergence under bidirectional coupling

**Theorem.** Consider the coupled disk model in Section 2 with \(c>|a|\), \(v_{max}=c+|a|\), and \(\beta\in\mathbb R\). Let \(z_k,z_P\) solve the filtered and projected clearance equations from the same initial state \(z_0\in[0,R)\), and let their lifted angular coordinates solve the stated angular equations from the same \(\theta_0\). Put
\[
\lambda=\sqrt{|a\beta|},\qquad
\Phi_\lambda(T)=
\begin{cases}
\sinh(\lambda T)/\lambda,&\lambda>0,\\
T,&\lambda=0.
\end{cases}
\]
Then, for every finite \(T\ge0\) and every \(k>0\),
\[
\sup_{0\le t\le T}|z_k(t)-z_P(t)|
\le \frac{v_{max}}{k}\cosh(\lambda T),
\]
\[
\sup_{0\le t\le T}|\theta_k(t)-\theta_P(t)|
\le \frac{|\beta|v_{max}}{k}\Phi_\lambda(T),
\]
and therefore, for the corresponding planar trajectories,
\[
\boxed{
\sup_{0\le t\le T}\|x_k(t)-x_P(t)\|
\le \frac{v_{max}}{k}
\left[\cosh(\lambda T)+R|\beta|\Phi_\lambda(T)\right].
}
\]
In particular, this is an explicit \(O(1/k)\) finite-horizon convergence estimate. It does not assert a uniform-in-time bound as \(T\to\infty\).

### Proof

Write \(p=z_P\), and define a comparison filter \(y\) driven by the *projected trajectory's* radial input:
\[
\dot y=-\min\{v(\theta_P(t)),ky\},\qquad y(0)=z_0.
\]
Because \(0<v(\theta_P(t))\le v_{max}\), the projected clearance \(p\) and comparison filter satisfy
\[
0\le y(t)-p(t)\le v_{max}/k.
\]
To see this, while \(p>0\), one has \(\dot y\ge\dot p=-v(\theta_P)\), hence \(y-p\ge0\). Whenever \(y-p\ge v_{max}/k\), then \(ky\ge v_{max}\ge v(\theta_P)\), so \(\dot y=\dot p\) and the difference cannot increase. Once \(p=0\), \(y\) is nonincreasing and nonnegative, so the same upper bound persists.

Next compare \(z_k\) with \(y\). The map \(g(z,v)=-\min\{v,kz\}\) is nonincreasing in \(z\) and 1-Lipschitz in \(v\). The scalar comparison inequality (or the upper Dini derivative of the absolute difference) gives
\[
|z_k(t)-y(t)|
\le \int_0^t|v(\theta_k(s))-v(\theta_P(s))|\,ds
\le |a|\int_0^t|\theta_k(s)-\theta_P(s)|\,ds.
\]
Combining the two comparisons, with
\(E(t)=|z_k(t)-z_P(t)|\) and
\(Q(t)=|\theta_k(t)-\theta_P(t)|\), yields
\[
E(t)\le \frac{v_{max}}{k}+|a|\int_0^t Q(s)\,ds.
\]
The angular equations give the exact relation
\[
Q(t)\le |\beta|\int_0^t E(s)\,ds.
\]
Substitution and reversal of integration order imply
\[
E(t)\le A+|a\beta|\int_0^t(t-s)E(s)\,ds,
\qquad A=v_{max}/k.
\]
The Volterra comparison inequality has solution bound
\[
E(t)\le A\cosh(\sqrt{|a\beta|}\,t).
\]
Integrating the angular inequality then gives
\[
Q(t)\le |\beta|A\Phi_\lambda(t).
\]
Finally, since both radii lie in \([0,R]\), the polar-coordinate chord estimate gives
\[
\|x_k-x_P\|
\le |z_k-z_P|+R|\theta_k-\theta_P|.
\]
Combining the estimates proves the result. \(\square\)

### Interpretation and limits

- The proof handles the feedback loop explicitly: angular mismatch perturbs radial speed, while clearance mismatch creates angular mismatch.
- The comparison filter \(y\) separates the ordinary high-gain boundary-layer lag from the additional coupling error.
- The rate is \(O(1/k)\) on every fixed horizon, with an explicit horizon-dependent constant.
- The \(\cosh(\lambda T)\) and \(\Phi_\lambda(T)\) factors do not establish an infinite-horizon bound. Whether this particular model admits a sharper global estimate remains a separate question.
- The theorem is specific to this polar disk model, sinusoidal angular dependence in radial speed, and clearance-affine angular speed. It is not a result for arbitrary coupled vector fields or arbitrary curved safe sets.

## 5. Counterexample target: no uniform-in-time estimate

Even if a finite-horizon \(C_T/k\) estimate holds, a uniform-in-time estimate is not automatic. The phase subsystem has feedback through \(\beta z\), and the radial-speed law depends on phase. A proof of an infinite-horizon bound would need additional structure (for example, a contraction or incremental-stability condition on the boundary angular dynamics). It is not justified by Lipschitz continuity alone.

A useful next test is to replace \(\Omega+\beta z\) by a smooth phase law \(b(\theta,z)\) whose boundary restriction \(b(\theta,0)\) has an expanding phase direction. Then determine whether an initial \(O(1/k)\) phase offset can grow to order one. This should be treated as a counterexample construction task, not as an established result.

## 6. Requirements for broader generalizations

A future theorem should state:
- the exact domain and barrier convention;
- regularity and uniform bounds for the coupled polar vector field;
- strict positive outward radial speed, if required;
- the solution concept at the projected boundary;
- constants uniform in \(k\) on each fixed horizon;
- whether the result is finite-horizon or uniform-in-time;
- a separate argument for any infinite-horizon claim.

**Current conclusion:** Theorem 4.8 establishes an explicit finite-horizon \\(O(1/k)\\) bound for the stated coupled model. Uniform-in-time convergence and extensions to more general coupling remain open.
