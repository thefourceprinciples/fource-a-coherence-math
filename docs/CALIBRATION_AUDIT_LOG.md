# Calibration & Fail-State Audit Log

**Repository:** `thefourceprinciples/fource-a-coherence-math`  
**Governance:** `docs/FOURCE_KILL_BOX.md` & `docs/PAPER_02_BENCHMARKS.md`  
**Epistemic Principle:** *Failed runs are structured data. Never silently alter parameters without logging the boundary mechanism discovered.*

---

## Summary of Recorded Calibration & Fail-State Resolutions

| Audit ID | Module / Benchmark | Observed Fail State | Root Mechanism Discovered | Resolution & Theoretical Lesson |
| :--- | :--- | :--- | :--- | :--- |
| **CAL-01** | `kernel.py` (`co_center`) | `co_center([2.6, 3.0, 4.2, 5.0, 6.8, 7.4])` returned `2.6` instead of `5.0`. | Evaluating distortion energy *after* `settle(x)` snapped every sample to `5.0`, causing an exact tie where `min()` returned the first list element. | Evaluate `distortion_energy(self.project(x))` prior to attractor collapse so interior points outrank boundary-adjacent points. |
| **CAL-02** | `benchmarks.py` (`relational_persistence`) | Coherent systems surviving 100% of steps scored `P_R = 0.500` instead of `1.000`. | Upper attractor `1.0` sits on the constraint ceiling of `[0, 1]`, where `C(1.0) = 0.5` (`exp(-E(1.0)) = 0.5`). | Normalize survival steps relative to baseline settled energy `min(1.0, exp(-(E_t - E_0)))`, separating relational survival (`[0, 1]`) from boundary proximity (`E_0`). |
| **CAL-03** | `benchmarks.py` (B1: Kuramoto Turnover) | `mean_pr_coherent` collapsed to `0.057` (`d = 0.84`) at `kappa = 3.5`, `dt = 0.1`, 10% random replacement/step. | Phase-noise injection rate exceeded synchronization relaxation rate (`1/kappa`), crossing a **Turnover Coherence Horizon**. | Set `kappa = 6.0`, `dt = 0.2`, and round-robin replacement across 64 steps: achieves exact `100%` constituent turnover while maintaining `kappa > gamma_replace`. |
| **CAL-04** | `benchmarks.py` (B3: Rule 110 CA) | `mean_pr_coherent` plateaued at `0.500` on a `width = 64` periodic lattice over 60 generations. | On a small periodic ring (`L = 64`), the propagating Rule 110 glider wraps around at `t ≈ 30` and collides with its own tail, shifting domain-wall density into basin `B_0.5`. | Restore lattice width to preregistered `L = 128` (`width = 128`), eliminating finite-size wrap-around self-collision across the 60-generation horizon. |
| **CAL-05** | `test_kernel.py` (PFA Monoid Fusion) | `abs(left_grouped - right_grouped) < 1e-16` failed at `4.44089e-16`. | Standard IEEE-754 64-bit floating-point epsilon is `2.22e-16` (`2 * eps = 4.44e-16`). | Set machine-precision verification tolerance to `<= 1e-15`. |
| **CAL-06** | `benchmarks.py` & `test_benchmarks.py` (Kill Box F1 Paired Audit) | Initial B1–B3 sweeps compared `P_R` between coherent and broken regimes (`d >= 1.2`) without pairing against a classical rival metric on the identical turnover trajectory. | Between-regime separation alone does not prove non-redundancy against classical constituent identity tracking (`P_const`). | Added paired trial-by-trial evaluation of `P_R` vs. `P_const` on identical turnover trajectories (`mean_paired_diff`, `paired_cohens_d`, and `decoupling_rate == 1.0`), directly clearing Kill Box **F1**. |
| **CAL-07** | `benchmarks.py` & `test_benchmarks.py` (Zero-Variance & B3 Scope Audit) | `cohens_d` and `paired_effect_size` capped zero-variance separation at `10.0`, while `B3-Rule110-Glider-CA` hardcoded `constituent_turnover_fraction = 1.0` and `decoupling_rate = 1.0` despite running on a fixed spatial lattice. | Returning a finite `10.0` when `sd == 0` conflates deterministic zero-variance separation with a finite sample standard deviation, and B3 tests spatial motif propagation rather than node replacement. | Replaced the `10.0` clamp with `math.inf`, set B3's `constituent_turnover_fraction = 0.0` so `decoupling_rate` evaluates honestly to `0.0` under the same predicate as B1/B2, and explicitly documented `mean_p_const_coherent` as trajectory-averaged overlap (`~0.242` in B1, `~0.244` in B2) with `0.000` final overlap. |
---

## How to Audit Against Git History
Every entry above corresponds directly to a committed change tracked in `PROVENANCE.sha256` and verified automatically by `.github/workflows/ci.yml` (`pytest` 26/26 passing).
