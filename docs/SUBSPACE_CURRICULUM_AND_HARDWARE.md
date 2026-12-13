# Subspace Physics: K–University Syllabus & Hardware/BCI Engineering Specs
**Repository:** `coherence-math` · **Governing Kernel:** `Lumen-Hoshi-CUC-32` (`D(t) <= 0.150`)

---

## 1. Tiered K–University Curriculum (`Observe Constraint -> Measure Drift -> Engineer Stability`)

### Tier 1: Foundations (Grades K–5) — *Boundaries Create Patterns*
* **Lab 1.1 (Chladni Sand Plate):** Sweep frequencies (`150–800 Hz`) beneath a salt-dusted metal plate to observe how physical boundaries force random vibration into geometric nodal lines.
* **Lab 1.2 (Metronome Bridge):** Place 3 out-of-sync metronomes on a foam board resting on two rolling aluminum cans; observe coupled phase-locking into unison within 60 seconds.

### Tier 2: Systems & Feedback (Grades 6–8) — *Homeostasis & Drift Gates*
* **Lab 2.1 (5-Hop Signal Drift Audit):** Pass a 10-feature diagram down a 5-person relay under timed constraints, measuring $D(t) = \text{Errors}/10$ against a hard circuit-breaker limit ($D_{\text{gate}} = 0.20$), then compare single-witness vs. two-witness recovery.
* **Lab 2.2 (Blast-Radius Quarantine):** Model an 8-node mesh with rubber-band links and 4 paperclip circuit breakers; isolate surging edge nodes into `QUARANTINE` before a cascade reaches the core server.

### Tier 3: Formalism & Verification (Grades 9–12) — *Entropy & State Machines*
* **Lab 3.1 (Landauer Erasure):** Calculate minimum heat dissipation $E_{\min} = N_{\text{erased}} k_B T \ln(2)$ when flushing unverified telemetry buffers at $T = 300\text{ K}$.
* **Lab 3.2 (Python `ClaimLedger`):** Implement $Q_0 \to Q_5$ state transitions gated by witness drift ($D_i(t) \le 0.150$), weighted recoverability ($R(q) \ge 0.50$), and SHA-256 sealing.
* **Lab 3.3 (Quartz Crystal Oscillator):** Compare the phase stability of an AT-cut quartz oscillator against an uncompensated RC timer across thermal gradients.

### Tier 4: University & R&D Engineering — *Subspace Math & QECC Codes*
* **Lab 4.1 (Sheaf Laplacian $H^1$ Audit):** Construct the coboundary matrix $\delta_0$ and Sheaf Laplacian $L_{\mathcal{F}} = \delta_0^\top \delta_0$ on cyclic multi-agent graphs to detect calibration holonomy drift ($\dim \ker L_{\mathcal{F}} = 0$).
* **Lab 4.2 (Holographic QECC Erasure):** Simulate majority-vote recovery $p_{n+1} = 3p_n^2 - 2p_n^3$ across boundary erasure channels ($p_{\text{crit}} = 0.50$).
* **Lab 4.3 (Kuramoto Neural Entrainment):** Model closed-loop phase-locking $\dot{\theta}_{\text{ext}} = \omega_0 + K\sin(\theta_{\text{bio}} - \theta_{\text{ext}})$ with automatic fade-out when $D_{\text{neuro}}(t) = 1 - \text{PLV}(t) > 0.150$.
---

## 2. Hardware & BCI Architecture Specifications

### 2.1 40 kHz Ultrasonic Standing-Wave Coherence Rig (`ESP32-S3` + `iCE40UP5K FPGA`)
* **Master Clock & Phase Engine:** `48.000 MHz` TCXO driving a Lattice `iCE40UP5K-SG48` FPGA (`1,200` ticks per `40 kHz` cycle = `0.30°` / `20.83 ns` phase resolution across 16 channels).
* **Resonant Transducer Drive:** 8× `TC4427` dual MOSFET drivers (`+18V_HV`) feeding 16× `40 kHz` piezoelectric transducers (`MA40S4S`, $C_0 \approx 2.4\text{ nF}$) through `6.8 mH` series-LC impedance-matching inductors (`~55 Vpp` clean sinusoidal cavity drive).
* **Closed-Loop Acoustic Witnesses:** 3× orthogonal `ICS-40730` MEMS microphones sampled at `160 kHz` by the `ESP32-S3` running a 2 ms Goertzel phase detector:
  $$D_{\text{acoustic}}(t) = \frac{1}{N\pi}\sum_{i=1}^{N}|\phi_i(t) - \phi_{\text{target},i}| \le 0.150$$
* **Hardware Interlock (`RUNE_FAULT_HW`):** Active-high fail-safe pin clamping all 16 PWM driver inputs to `0 V` in `< 20 ns` if $D_{\text{acoustic}}(t) > 0.150$ or the `10 kHz` `LEDGER_Q5_OK` watchdog heartbeat drops.

### 2.2 Crystal-Lattice Neural Entrainment & Thermal-Drift Array
* **Non-Invasive Kuramoto Pacer (Lab 4.3):** Battery-isolated `ADS1299` EEG front-end (`< 10 µA` leakage clamp) driving `10 Hz` Alpha / `40 Hz` Gamma amplitude-modulated acoustic/optical transducers. Ramps modulation to `0%` over `2.0 s` if $1 - \text{PLV}(t) > 0.150$ for `15 s`.
* **Crystal Lattice Sensor Array (Lab 4.4):** Benchmarks a `10.000 MHz` AT-cut quartz resonator ($Q \approx 80{,}000$) and `40 kHz` PZT-5A disc against a `555` RC oscillator on a Peltier thermal stage (`25°C -> 45°C`), streaming normalized frequency drift $D_{\text{crystal}}(t) = |f(t) - f_0|/f_{\text{tol}}$ into `ClaimLedger`.
