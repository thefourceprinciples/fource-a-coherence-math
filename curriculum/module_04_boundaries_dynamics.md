# MATH 240 — Module 4: Inequalities, Boundaries, and Projected Dynamics

**Return Phrase:** *Stay inside the manifold. (Boundaries redirect flow; crossing them breaks identity.)*  
**Reference Implementation:** `src/coherence_math/dynamics.py` (Milestone 2)  
**Related Archive Layer:** Continuous-Time Formulations & Coherence Horizon Hypothesis (CHH)

---

## 1. Learning Objectives
By the end of this module, students will be able to:
1. Upgrade classical algebraic inequalities ($a \le x \le b$) into **Feasible Constraint Manifolds** $K \subset \mathbb{H}$ and **Safe Superlevel Sets** $S = \{x \in \mathbb{R}^n \mid h(x) \ge 0\}$.
2. Formulate continuous-time **Projected Dynamical Systems (PDS)** $\dot{x}(t) = \Pi_K(x(t), -F(x(t)))$ and decompose vector fields via **Moreau's Theorem** into tangent and normal cones.
3. Connect stationary equilibria of projected flows to **Variational Inequalities (VIs)** on convex constraint sets.
4. Smooth discontinuous boundary reflections on non-convex domains using **Control Barrier Functions (CBFs)** and identify **Coherence Horizons** ($\partial B_i$).

---

## 2. From Static Inequalities to Viability Boundaries
In standard college algebra (MATH 101), inequalities define static shaded regions on a number line or Cartesian plane (e.g., $2x + 3y \le 12$). Once shaded, the boundary plays no dynamical role.

In Coherence Mathematics, an inequality defines an **admissible viability regime** $K$. When a system evolves continuously over time—driven by an energy gradient $-\nabla E(x)$ or nominal vector field $-F(x)$—reaching the boundary $\partial K$ does not stop time; it **redirects the trajectory** along the boundary or triggers a catastrophic loss of organization (**Coherence Horizon**).

---

## 3. Formal Definitions

### Definition 4.1: Projected Dynamical System (PDS)
Let $\mathbb{H}$ be a Hilbert space (such as $\mathbb{R}^n$ with the standard Euclidean inner product $\langle \cdot, \cdot \rangle$), and let $K \subset \mathbb{H}$ be a nonempty, closed, and convex constraint set. Given a Lipschitz continuous vector field $-F: K \to \mathbb{H}$, the **Projected Dynamical System** is governed by:
$$\dot{x}(t) = \Pi_K\bigl(x(t), -F(x(t))\bigr)$$
where the directional projection operator $\Pi_K(x, v)$ restricts any candidate velocity vector $v \in \mathbb{H}$ at $x \in K$ to keep the trajectory inside $K$:
$$\Pi_K(x, v) = \lim_{\delta \to 0^+} \frac{P_K(x + \delta v) - x}{\delta}$$
and $P_K(z) = \arg\min_{y \in K} \|z - y\|$ is the Euclidean metric projection onto $K$.

### Definition 4.2: Normal Cone and Tangent Cone
At any point $x \in K$:
1. The **Normal Cone** $N_K(x)$ is the set of all outward-pointing vectors forming an obtuse or right angle with every feasible direction into $K$:
   $$N_K(x) = \bigl\{\xi \in \mathbb{H} \;\big|\; \langle \xi, z - x \rangle \le 0, \; \forall z \in K\bigr\}$$
   *(Note: If $x$ lies strictly in the interior $\operatorname{int}(K)$, then $N_K(x) = \{0\}$.)*
2. The **Tangent Cone** $T_K(x)$ is the polar dual cone of admissible velocities pointing into or tangent to $K$.

### Definition 4.3: Control Barrier Function (CBF)
When $K$ is **non-convex**, the metric projection $P_K(z)$ may fail to be unique or directionally differentiable. Instead, let the safe viability region $S$ be the superlevel set of a continuously differentiable function $h: \mathbb{R}^n \to \mathbb{R}$:
$$S = \bigl\{x \in \mathbb{R}^n \;\big|\; h(x) \ge 0\bigr\}$$
A nominal flow $\dot{x} = f(x)$ is rendered forward-invariant on $S$ by solving a quadratic program enforcing the **CBF Nagumo-type condition**:
$$\dot{h}(x) = \nabla h(x) \cdot \dot{x} \ge -\alpha\bigl(h(x)\bigr)$$
where $\alpha$ is an extended class-$\mathcal{K}$ function ($\alpha(0) = 0$ and strictly increasing).

---

## 4. Core Theorems & Proofs

### Theorem 4.1: Moreau's Orthogonal Cone Decomposition
**Statement:** For any nonempty closed convex set $K \subset \mathbb{H}$, any $x \in K$, and any velocity vector $v \in \mathbb{H}$, the projected velocity decomposes uniquely into orthogonal tangent and normal components:
$$\Pi_K(x, v) = P_{T_K(x)}(v) = v - P_{N_K(x)}(v)$$
with $\langle P_{T_K(x)}(v), P_{N_K(x)}(v) \rangle = 0$.

**Physical Meaning:** Along the boundary $\partial K$, the constraint exerts the **minimal normal reaction force** $-P_{N_K(x)}(v)$ required to cancel the outward-pushing component of $v$, allowing the system to slide smoothly along the tangent cone without leaving $K$.

### Theorem 4.2: Equivalence of Stationary Points and Variational Inequalities
**Statement:** A state $x^* \in K$ is a stationary equilibrium of the Projected Dynamical System ($\Pi_K(x^*, -F(x^*)) = 0$) if and only if $x^*$ solves the **Variational Inequality (VI)**:
$$\bigl\langle F(x^*), x - x^* \bigr\rangle \ge 0, \quad \forall x \in K$$

**Proof:**
1. ($\Leftarrow$) Suppose $\langle F(x^*), x - x^* \rangle \ge 0$ for all $x \in K$. Multiplying by $-1$ gives $\langle -F(x^*), x - x^* \rangle \le 0$ for all $x \in K$. By Definition 4.2, this means $-F(x^*) \in N_K(x^*)$. Applying Moreau's Decomposition (Theorem 4.1), $P_{N_K(x^*)}(-F(x^*)) = -F(x^*)$, so:
   $$\Pi_K\bigl(x^*, -F(x^*)\bigr) = -F(x^*) - (-F(x^*)) = 0$$
2. ($\Rightarrow$) Conversely, if $\Pi_K(x^*, -F(x^*)) = 0$, then $-F(x^*) = P_{N_K(x^*)}(-F(x^*)) \in N_K(x^*)$, which by definition implies $\langle -F(x^*), x - x^* \rangle \le 0$, or $\langle F(x^*), x - x^* \rangle \ge 0$ for all $x \in K$. $\blacksquare$

### Theorem 4.3: Pointwise High-Gain Limit of the CBF-QP Filter

Let \(S=\{x\in\mathbb{R}^n:h(x)\ge 0\}\), where \(h\in C^1\), and suppose \(\nabla h(x)\ne 0\) at every boundary point under consideration. Let \(f:S\to\mathbb{R}^n\) be continuous. For each gain \(k>0\), define the CBF-filtered velocity as the unique solution of

\[
u_k(x)=\arg\min_{u\in\mathbb{R}^n}\frac12\|u-f(x)\|^2
\quad\text{subject to}\quad
\nabla h(x)^T u\ge -k h(x).
\]

Then, for every fixed \(x\in S\),

\[
\lim_{k\to\infty}u_k(x)=
\begin{cases}
f(x), & h(x)>0,\\[2mm]
P_{T_S(x)}f(x), & h(x)=0,
\end{cases}
\]

where at a regular boundary point
\(T_S(x)=\{v:\nabla h(x)^Tv\ge0\}\). Thus the pointwise high-gain limit agrees with the projected velocity at each fixed interior or regular-boundary point.

**Proof.** Write \(a=\nabla h(x)\) and \(b=-kh(x)\). Projection of \(f(x)\) onto the feasible half-space gives

\[
u_k(x)=f(x)+
\frac{\max\{0,-kh(x)-a^Tf(x)\}}{\|a\|^2}a
\]

when \(a\ne0\); if the constraint is already satisfied, the correction is zero. If \(h(x)>0\), then \(-kh(x)-a^Tf(x)<0\) for all sufficiently large \(k\), so \(u_k(x)=f(x)\) eventually. If \(h(x)=0\), the expression is exactly the Euclidean projection of \(f(x)\) onto the tangent half-space \(a^Tu\ge0\), independently of \(k\). This proves the claim. \(\square\)

**Uniformity qualification.** The convergence is uniform on compact subsets bounded a positive distance inside \(S\), because \(h\) then has a positive lower bound and the correction vanishes for all sufficiently large \(k\). It is not, in general, uniform on the entire closed safe set: the active CBF correction occupies a gain-dependent boundary layer.

**Important limitation.** This is a pointwise statement about the filtered vector field. It does not prove convergence of solution trajectories on compact time intervals. Trajectory convergence requires a separate argument controlling the shrinking boundary layer, existence and uniqueness of the limiting projected solution, and the effect of discretization. The stronger trajectory-convergence assertion is therefore retained as an open conjecture/research target, not as a theorem established by this result.

---

### Theorem 4.4: Finite-Horizon Trajectory Error for a Flat Boundary

This theorem establishes trajectory convergence in a solvable special case. It is not a general curved-boundary result.

Let the safe set be the half-space
\[
S=\{(y,z)\in\mathbb{R}^{n-1}\times\mathbb{R}:z\ge0\},
\qquad h(y,z)=z,
\]
and let the constant nominal vector field be
\[
f(y,z)=(v,-c),\qquad c>0.
\]
For gain \(k>0\), let \(x_k(t)\) solve the CBF-filtered ODE
\[
\dot x_k(t)=\arg\min_u\tfrac12\|u-f\|^2
\quad\text{s.t.}\quad \nabla h^Tu\ge-kh(x_k(t)),
\]
with initial state \(x_k(0)=(y_0,z_0)\in S\). Let \(x_P(t)\) be the PDS solution with the same initial state.

Then both trajectories have identical tangential coordinates, and for every \(t\ge0\),
\[
\boxed{\|x_k(t)-x_P(t)\|\le\frac{c}{e k}.}
\]
Consequently, for every finite \(T>0\),
\[
\sup_{t\in[0,T]}\|x_k(t)-x_P(t)\|
\le\frac{c}{e k}\longrightarrow0.
\]

**Proof.** Since \(\nabla h=(0,\ldots,0,1)\), the QP leaves the tangential component unchanged and sets the normal velocity to
\[
\dot z_k=\max\{-c,-kz_k\}.
\]
The PDS normal coordinate is
\[
z_P(t)=\max\{z_0-ct,0\}.
\]
If \(z_0\ge c/k\), the CBF solution first follows \(z_0-ct\) until it reaches \(c/k\), at time \(t_a=(z_0-c/k)/c\), and thereafter follows
\[
z_k(t)=\frac{c}{k}e^{-k(t-t_a)}.
\]
During the transition interval \(t_a\le t\le t_a+1/k\), set \(s=k(t-t_a)\in[0,1]\). Then
\[
z_k-z_P=\frac{c}{k}(e^{-s}-1+s)
\le\frac{c}{ek},
\]
because \(e^{-s}-1+s\) is increasing on \([0,1]\) and equals \(1/e\) at \(s=1\). After that interval, \(z_P=0\) and \(z_k\le c/(ek)\).

If \(0\le z_0<c/k\), then \(z_k(t)=z_0e^{-kt}\). Before the PDS reaches zero, writing \(s=kt\) and \(q=kz_0/c\in[0,1)\) gives
\[
z_k-z_P=\frac{c}{k}(qe^{-s}-q+s),
\]
whose maximum on \([0,q]\) occurs at \(s=q\) and is \((c/k)qe^{-q}\le c/(ek)\). After the PDS reaches zero, \(z_k\) decreases from this same upper bound. Thus the bound holds in both cases. Tangential coordinates coincide because both systems have constant tangential velocity \(v\). Hence the Euclidean trajectory error equals the absolute normal-coordinate error, proving the claim. \(\square\)

**Scope.** The estimate is exact for a flat boundary, constant outward normal drift, and Euclidean CBF-QP filtering. It supplies a rigorous benchmark and a rate of order \(1/k\). It does not establish the same rate—or even general trajectory convergence—for curved safe sets or state-dependent vector fields.

### Theorem 4.5: Finite-Horizon Trajectory Error for a Spherical Boundary

This result extends the exact trajectory estimate to a curved safe boundary, under a radial-symmetry assumption.

Let
\[
S=\{x\in\mathbb R^n:0<\|x\|\le R\},\qquad h(x)=R-\|x\|,
\]
and consider the constant-speed radial outward nominal field
\[
f(x)=c\frac{x}{\|x\|},\qquad c>0.
\]
For gain \(k>0\), let \(x_k(t)\) solve the Euclidean CBF-QP
\[
\dot x_k=\arg\min_u\tfrac12\|u-f(x_k)\|^2
\quad\text{s.t.}\quad
\nabla h(x_k)^Tu\ge-kh(x_k),
\]
from any initial state \(x_0\in S\). Let \(x_P(t)\) be the projected dynamical system with the same initial state. Then, for every \(t\ge0\),
\[
\boxed{\|x_k(t)-x_P(t)\|\le\frac{c}{ek}.}
\]
In particular, the convergence is uniform on every finite time interval with an explicit \(O(1/k)\) rate.

**Proof.** Write \(r=\|x\|\) and \(n=x/r\). Along the trajectories, the direction \(n\) remains constant because both the nominal and filtered velocities are radial. Since \(\nabla h=-n\), the CBF constraint is
\[
-n^Tu\ge-k(R-r),\quad\text{equivalently}\quad n^Tu\le k(R-r).
\]
The Euclidean projection of \(cn\) onto this half-space is
\[
u_k=\min\{c,k(R-r_k)\}\,n.
\]
Consequently, with the clearance coordinate \(z_k=R-r_k\),
\[
\dot z_k=-\min\{c,kz_k\}=\max\{-c,-kz_k\}.
\]
For the PDS, the radial coordinate moves outward at speed \(c\) until it reaches the sphere and is then projected to zero normal velocity. Thus
\[
z_P(t)=\max\{z_0-ct,0\},\qquad z_0=R-\|x_0\|.
\]
These are exactly the scalar dynamics and initial clearance of Theorem 4.4. Its bound gives
\[
|z_k(t)-z_P(t)|\le c/(ek).
\]
Because the two trajectories remain on the same ray, their Euclidean distance is precisely this radial-coordinate difference. This proves the result. \(\square\)

**Scope and limitation.** The boundary is genuinely curved (a sphere), but the vector field is specially aligned with its radial normal and has constant magnitude. The theorem does not cover tangential drift, non-radial state dependence, general curved hypersurfaces, or interactions between curvature and tangential motion. The function \(R-\|x\|\) is not differentiable at the sphere's center; the theorem is stated on the punctured ball and the initial state is therefore required to be nonzero. This is a curved-boundary benchmark, not a general curved-boundary convergence theorem.

---

### Theorem 4.6: Spherical Boundary with Uniform Rotational Tangential Drift

Let \(S=\{x\in\mathbb R^2:\|x\|\le R\}\), \(h(x)=R-\|x\|\), and \(J=\begin{pmatrix}0&-1\\1&0\end{pmatrix}\). For \(c>0\) and constant \(\omega\in\mathbb R\), set \(f(x)=c x/\|x\|+\omega Jx\). For any nonzero safe initial state, the Euclidean CBF-QP trajectory and PDS trajectory satisfy
\[
\|x_k(t)-x_P(t)\|\le c/(ek)\qquad(t\ge0).
\]

**Proof.** Put \(r=\|x\|\), \(n=x/r\), and \(z=R-r\). Since \(n^TJx=0\), the CBF constraint \(\nabla h^Tu\ge-kh\) is \(n^Tu\le kz\). Euclidean projection therefore clips only the radial component:
\[
\dot x_k=\min(c,kz_k)n_k+\omega Jx_k.
\]
In polar coordinates, \(\dot r_k=\min(c,k(R-r_k))\) and \(\dot\theta_k=\omega\). The PDS has the same angular equation and radial velocity \(c\) in the interior, zero at the boundary. Both clearances consequently satisfy the scalar dynamics of Theorem 4.4. Their radial difference is at most \(c/(ek)\); since their angles coincide, this is also their Euclidean distance. \(\square\)

**Scope.** This permits uniform rotational tangential motion only. It does not cover state-dependent angular velocity or arbitrary coupled dynamics. The origin is excluded because the distance barrier is nonsmooth there.

### Theorem 4.7: Finite-Horizon Bound with State-Dependent Angular Velocity

This theorem allows the tangential angular speed to depend on position. Unlike Theorems 4.4–4.6, the CBF-filtered and PDS trajectories need not maintain the same angular coordinate. The result is therefore finite-horizon, with a Grönwall growth factor.

Let \(S=\{x\in\mathbb R^2:\|x\|\le R\}\), \(h(x)=R-\|x\|\), \(J=\begin{pmatrix}0&-1\\1&0\end{pmatrix}\), and
\[
f(x)=c\frac{x}{\|x\|}+\omega(x)Jx,\qquad c>0.
\]
Assume \(x_0\ne0\), \(\|x_0\|\le R\), and \(\omega\) is \(L\)-Lipschitz on the annulus \(\mathcal A=\{x:r_0\le\|x\|\le R\}\), where \(r_0=\|x_0\|>0\). Let \(x_k\) be the Euclidean CBF-QP trajectory with gain \(k>0\), and \(x_P\) the PDS trajectory, both initialized at \(x_0\). Then for every finite \(T\ge0\),
\[
\boxed{\sup_{0\le t\le T}\|x_k(t)-x_P(t)\|
\le \frac{c}{ek}\exp(LRT).}
\]

**Proof.** Write the trajectories in polar coordinates with continuous angle lifts and the same initial angle:
\[
x_i(t)=r_i(t)(\cos\theta_i(t),\sin\theta_i(t)),\quad i\in\{k,P\}.
\]
The radial dynamics are unaffected by the tangential term, because \(Jx\) is orthogonal to \(x\). Thus Theorem 4.4 gives
\[
|r_k(t)-r_P(t)|\le\delta,\qquad \delta=\frac{c}{ek}.
\]
Both radii are nondecreasing and at least \(r_0\), so both trajectories remain in \(\mathcal A\). Their angular equations are
\[
\dot\theta_k=\omega(x_k),\qquad \dot\theta_P=\omega(x_P).
\]
Let \(q(t)=|\theta_k(t)-\theta_P(t)|\). Absolute continuity and Lipschitz continuity imply, almost everywhere,
\[
\dot q(t)\le L\|x_k(t)-x_P(t)\|
\le L\bigl(|r_k-r_P|+R q(t)\bigr)
\le L(\delta+Rq(t)).
\]
With \(q(0)=0\), Grönwall's inequality yields
\[
q(t)\le\frac{\delta}{R}\bigl(e^{LRt}-1\bigr)
\]
(for \(L=0\), this is interpreted by continuity as \(q(t)=0\)). Finally,
\[
\|x_k-x_P\|
\le |r_k-r_P|+R q(t)
\le\delta+\delta(e^{LRt}-1)
=\delta e^{LRt}.
\]
Taking the supremum over \(t\in[0,T]\) proves the estimate. \(\square\)

**Interpretation and limitations.** The radial safety-filter error remains \(O(1/k)\). State-dependent angular speed converts radial mismatch into phase mismatch; Lipschitz continuity controls that coupling, producing a finite-horizon bound that grows at most as \(e^{LRT}\). This estimate does not provide a time-uniform bound as \(T\to\infty\) when \(L>0\). It also does not cover arbitrary tangential vector fields, non-Lipschitz angular laws, or general curved boundaries. The nonzero initial radius is required because \(h(x)=R-\|x\|\) and \(x/\|x\|\) are undefined or nonsmooth at the origin.


### Theorem 4.9: Finite-Horizon Convergence under Lipschitz Angular Coupling

This result replaces the particular angular laws in Theorems 4.7–4.8 with a general Lipschitz angular dynamics law. The radial speed may depend on angle, but not on clearance.

Let
\[
S=\{x\in\mathbb R^2:0<\|x\|\le R\},\qquad h(x)=R-\|x\|,
\]
and write \(z=R-r\) for radial clearance and \(\theta\in\mathbb R\) for a continuous polar-angle lift. Consider the nominal field
\[
f(r,\theta)=v(\theta)e_r+r\,b(\theta,z)e_\theta,
\]
where \(e_r=(\cos\theta,\sin\theta)\) and \(e_\theta=(-\sin\theta,\cos\theta)\). Assume:
- \(0<v_{\min}\le v(\theta)\le v_{\max}<\infty\) for every \(\theta\);
- \(v\) is globally \(L_v\)-Lipschitz;
- \(b:\mathbb R\times[0,R]\to\mathbb R\) is globally \(L_b\)-Lipschitz in the \(\ell^1\) metric:
  \[
  |b(\theta_1,z_1)-b(\theta_2,z_2)|
  \le L_b(|\theta_1-\theta_2|+|z_1-z_2|).
  \]

For any common initial state with \(0\le z_0<R\) and angle \(\theta_0\), let \((z_k,\theta_k)\) be the Euclidean CBF-QP trajectory with gain \(k>0\), and let \((z_P,\theta_P)\) be the projected dynamical system (PDS) trajectory. Then, for every finite \(T\ge0\),
\[
\boxed{
\sup_{0\le t\le T}\|x_k(t)-x_P(t)\|
\le
\frac{\max\{1,R\}\,v_{\max}}{k}
\exp((L_v+L_b)T).
}
\]
Thus the trajectories converge uniformly on every fixed finite horizon at rate \(O(1/k)\).

**Proof.** Since the barrier gradient is \(-e_r\), the CBF constraint clips only the outward radial component. The two systems therefore satisfy
\[
\begin{aligned}
\dot z_k&=-\min\{v(\theta_k),kz_k\},&
\dot\theta_k&=b(\theta_k,z_k),\\
\dot z_P&=-v(\theta_P)\quad(z_P>0),&
\dot z_P&=0\quad(z_P=0),&
\dot\theta_P&=b(\theta_P,z_P).
\end{aligned}
\]
All clearances remain in \([0,R)\).

First define a comparison clearance \(y\) driven by the PDS angular path:
\[
\dot y=-\min\{v(\theta_P(t)),ky\},\qquad y(0)=z_0.
\]
Writing \(p=z_P\), comparison gives \(y\ge p\). Moreover,
\[
0\le y(t)-p(t)\le \frac{v_{\max}}{k}.
\]
Indeed, while \(p>0\), \(y-p\) cannot cross below zero because \(-\min(v(\theta_P),ky)\ge-v(\theta_P)=\dot p\). If \(y-p\ge v_{\max}/k\), then \(ky\ge v_{\max}\ge v(\theta_P)\), so the two clearance derivatives agree and the difference cannot increase. Once \(p=0\), \(y\) is nonincreasing and nonnegative, so the same bound persists.

Next set
\[
E(t)=|z_k(t)-z_P(t)|,\qquad
Q(t)=|\theta_k(t)-\theta_P(t)|.
\]
The scalar map \(g(z,q)=-\min\{q,kz\}\) is nonincreasing in \(z\) and 1-Lipschitz in \(q\). The standard scalar contraction estimate for two solutions driven by \(q_k(t)=v(\theta_k(t))\) and \(q_P(t)=v(\theta_P(t))\) yields
\[
|z_k(t)-y(t)|
\le\int_0^t|q_k(s)-q_P(s)|\,ds
\le L_v\int_0^t Q(s)\,ds.
\]
Combining this with the comparison-clearance bound gives
\[
E(t)\le \frac{v_{\max}}{k}+L_v\int_0^tQ(s)\,ds.
\]
The angular equations and the Lipschitz assumption on \(b\) give
\[
Q(t)\le L_b\int_0^t(E(s)+Q(s))\,ds.
\]
For \(U(t)=E(t)+Q(t)\), these inequalities imply
\[
U(t)\le \frac{v_{\max}}{k}
 +(L_v+L_b)\int_0^tU(s)\,ds.
\]
Grönwall's inequality therefore gives
\[
U(t)\le\frac{v_{\max}}{k}e^{(L_v+L_b)t}.
\]
Finally, since both radii lie in \([0,R]\), the polar-coordinate chord estimate gives
\[
\|x_k-x_P\|
\le |r_k-r_P|+R|\theta_k-\theta_P|
=E+RQ
\le\max\{1,R\}U.
\]
Taking the supremum over \(0\le t\le T\) proves the claimed bound. \(\square\)

**Scope and limitations.** The theorem permits arbitrary globally Lipschitz angular laws depending on both angle and clearance, and positive bounded Lipschitz radial speed depending on angle. It does not permit radial speed to depend on clearance; that dependence can destroy the monotonicity used in the scalar comparison argument and requires additional structural assumptions. The estimate is finite-horizon only and generally grows with \(T\); it is not a uniform-in-time convergence theorem. It is a result for this polar disk model, not for arbitrary safe sets or arbitrary vector fields. The origin is excluded because the radial barrier and polar coordinates are singular there.


## 5. Worked Example: Gradient Descent on a Bounded Interval
Consider $K = [0, 10] \subset \mathbb{R}$ and distortion energy $E(x) = \frac{1}{2}(x - 14)^2$, so the unconstrained gradient descent vector field is $-F(x) = -\nabla E(x) = -(x - 14) = 14 - x$.
* At $x = 6 \in \operatorname{int}(K)$: $N_K(6) = \{0\}$, so $\dot{x} = 14 - 6 = +8$ (moves unimpeded toward $10$).
* At $x = 10 \in \partial K$: The unconstrained velocity is $-F(10) = +4 > 0$, pointing outside $[0, 10]$. The normal cone at the upper boundary is $N_K(10) = [0, +\infty)$. Thus $P_{N_K(10)}(+4) = +4$, and:
  $$\dot{x}(t) = \Pi_K(10, +4) = 4 - 4 = 0$$
* **Variational Inequality Check:** At $x^* = 10$, $F(10) = 10 - 14 = -4$. For every $x \in [0, 10]$, $(x - 10) \le 0$, so:
  $$\bigl\langle F(10), x - 10 \bigr\rangle = (-4)(x - 10) \ge 0$$
  confirming $x^* = 10$ is a constrained equilibrium even though $\nabla E(10) \neq 0$.

---

## 6. Problem Set 4

### Analytical Problems
1. **2D Box Projection:** Let $K = [0, 5] \times [0, 5] \subset \mathbb{R}^2$. At the corner point $x = (5, 5)$, write out the exact set definitions for the Normal Cone $N_K(5, 5)$ and Tangent Cone $T_K(5, 5)$. Compute $\Pi_K((5, 5), v)$ for $v = (3, -2)$ and for $v = (4, 1)$.
2. **Variational Inequality Equilibrium:** Let $K = \{x \in \mathbb{R}^2 \mid x_1 + x_2 \le 4, \; x_1 \ge 0, \; x_2 \ge 0\}$ and $E(x) = \frac{1}{2}\bigl((x_1 - 3)^2 + (x_2 - 3)^2\bigr)$. Use Theorem 4.2 to find the unique constrained stationary point $x^* \in K$ of $\dot{x} = \Pi_K(x, -\nabla E(x))$.
3. **Control Barrier Function Design:** Let the safe disk of radius $R = 2$ be defined by $h(x_1, x_2) = 4 - x_1^2 - x_2^2 \ge 0$ with linear class-$\mathcal{K}$ function $\alpha(h) = 2h$. At the boundary point $x = (2, 0)$, write out the exact linear inequality constraint that $\dot{h}(x) \ge -\alpha(h(x))$ imposes on the velocity vector $\dot{x} = (\dot{x}_1, \dot{x}_2)$.
