# Module 4 — Theorem 4.3 replacement and proof boundary

## Decision

The original Theorem 4.3 asserted uniform convergence of CBF-filtered trajectories to projected-dynamical-system (PDS) trajectories as the CBF gain tends to infinity. That assertion was not supported by the supplied assumptions or proof. Replace it with the pointwise high-gain limit theorem below. Keep trajectory convergence explicitly open pending a separate proof.

## Mathematical setup

Let \(S=\{x:h(x)\ge0\}\), with \(h\in C^1\), and let \(f\) be continuous. At a state where \(\nabla h(x)\ne0\), the Euclidean CBF-QP is

\[
u_k(x)=\arg\min_u\frac12\|u-f(x)\|^2
\quad\text{s.t.}\quad \nabla h(x)^Tu\ge-kh(x).
\]

Its exact solution is the projection of \(f(x)\) onto one closed half-space:

\[
u_k(x)=f(x)+
\frac{\max\{0,-kh(x)-\nabla h(x)^Tf(x)\}}
{\|\nabla h(x)\|^2}\nabla h(x).
\]

## Proven result: pointwise operator limit

For each fixed interior point \(x\) with \(h(x)>0\), the inequality becomes inactive for all sufficiently large \(k\), so \(u_k(x)=f(x)\) eventually.

At a regular boundary point with \(h(x)=0\), the constraint is \(\nabla h(x)^Tu\ge0\). The QP solution is exactly the Euclidean projection of \(f(x)\) onto the tangent half-space \(T_S(x)\). Therefore

\[
\lim_{k\to\infty}u_k(x)=
\begin{cases}
f(x),&h(x)>0,\\
P_{T_S(x)}f(x),&h(x)=0.
\end{cases}
\]

This establishes pointwise agreement with the PDS projected velocity at every fixed interior point and every regular boundary point.

### Uniformity boundary

On any compact subset \(C\subset\operatorname{int}(S)\) with \(\inf_C h>0\), continuity and boundedness of \(\nabla h^Tf\) imply that the CBF constraint is inactive everywhere on \(C\) once \(k\) is sufficiently large. Hence convergence is eventually exact and uniform on such a set.

Uniform convergence on all of \(S\) does not follow. For example, take \(S=[0,\infty)\), \(h(x)=x\), and \(f(x)=-1\). For \(x>0\), the filtered velocity is \(u_k(x)=\max(-1,-kx)\), while the PDS velocity is \(-1\) in the interior and \(0\) at the boundary. For every \(k\), points arbitrarily close to zero from the interior have filtered velocity arbitrarily close to zero while the PDS velocity remains \(-1\). The supremum of the pointwise discrepancy over \(S\) is therefore 1, so convergence is not uniform on the closed safe set.

## What remains unproved: trajectory convergence

The pointwise operator limit is not sufficient to conclude uniform convergence of trajectories. In particular, pointwise convergence of vector fields does not by itself imply convergence of their solution curves when the limiting field is discontinuous at the boundary.

A valid trajectory theorem will need, at minimum, a clearly specified solution concept and assumptions that guarantee:
1. existence (and, if uniqueness is claimed, uniqueness) of the PDS solution;
2. regularity of the boundary and nonvanishing barrier gradient in the relevant region;
3. existence and forward completeness of the CBF-filtered solutions;
4. a uniform estimate on the cumulative effect of the gain-dependent boundary layer;
5. control of initial conditions, time horizon, and any numerical discretization error.

A plausible next route is to formulate the CBF dynamics as a penalized/regularized approximation to a normal-cone differential inclusion and then establish a finite-horizon error bound. This route is a research plan, not a result claimed here.

## Relationship to the numerical experiment

The disk gain-sweep experiment is consistent with trajectory convergence for its selected vector field, initial condition, finite horizon, and discretization. It does not prove the general trajectory theorem. The observed small positive safe-set violations in explicit-Euler CBF integration are discretization effects and must not be confused with continuous-time forward invariance.

## Required curriculum language

Use the replacement theorem in Section 4 of Module 4. Label the trajectory-convergence statement as an open conjecture or research target until a complete proof with explicit hypotheses and quantified error bound is supplied.
