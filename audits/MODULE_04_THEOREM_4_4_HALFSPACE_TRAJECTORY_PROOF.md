# Theorem 4.4 — Exact half-space trajectory convergence

## Statement

For \(S=\{(y,z):z\ge0\}\), barrier \(h(y,z)=z\), and constant nominal field \(f=(v,-c)\) with \(c>0\), the Euclidean CBF-QP filter at gain \(k>0\) yields
\[
\dot y_k=v,\qquad \dot z_k=\max(-c,-kz_k).
\]
The PDS with the same initial state yields
\[
\dot y_P=v,\qquad z_P(t)=\max(z_0-ct,0).
\]
For every initial state \(z_0\ge0\) and all \(t\ge0\),
\[
\|x_k(t)-x_P(t)\|\le c/(ek).
\]

## Proof review

The QP is a Euclidean projection onto the scalar half-line constraint \(u_z\ge-kz\). Its tangential coordinates are unchanged. The scalar CBF ODE is piecewise linear/exponential and admits an explicit solution. The proof in the curriculum treats the two initial regimes \(z_0\ge c/k\) and \(z_0<c/k\) separately and bounds the maximum discrepancy by \(c/(ek)\). The estimate is global in time for this model, and therefore implies uniform convergence on every compact time interval with rate \(O(k^{-1})\).

## Why this matters

This is a genuine trajectory theorem, unlike the preceding pointwise operator-limit theorem. It supplies a clean verification target for numerical implementations and a baseline rate against which curved-boundary/state-dependent cases can be compared.

## Strict limitation

The proof relies on a flat boundary, constant vector field, and constant outward normal drift. It does not prove the original general claim for arbitrary nonconvex safe sets, curved boundaries, or state-dependent fields. Generalization remains open.
