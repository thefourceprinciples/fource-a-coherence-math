# NSTCC Channel-Observable Contract V1

**Status:** research specification; not an experimental validation  
**Scope:** the (^{60}\mathrm{Ni}) 1332.501 keV (2^+\rightarrow0^+) E2 transition  
**Depends on:** channel-resolved rates introduced in NSTCC-008 Sweep 13

## 1. Purpose

The model must connect each nuclear decay channel to a distinct, testable
observable. A total lifetime alone cannot identify how the transition's
non-photon width is partitioned. The model therefore exposes three partial
rates:

- \(\lambda_\gamma\): gamma emission;
- \(\lambda_e\): atomic-electron internal conversion;
- \(\lambda_\pi\): internal electron-positron pair formation (IPF).

For the current single-transition model,

\[
\lambda_{\mathrm{tot}}=\lambda_\gamma+\lambda_e+\lambda_\pi,
\qquad
b_i=\frac{\lambda_i}{\lambda_{\mathrm{tot}}}.
\]

For shell \(s\), \(\lambda_{e,s}=\alpha_s\lambda_\gamma\), and
\(\lambda_e=\sum_s\lambda_{e,s}\). Pair formation is
\(\lambda_\pi=\alpha_\pi\lambda_\gamma\). These are channel rates,
not detector count rates.

## 2. Benchmark inputs and evidentiary status

The NNDC/ENSDF adopted evaluation lists the 1332.501(5) keV E2 transition
from the 1332.514 keV (2^+) level to the (0^+) ground state. It gives
\(\alpha=0.0001625(23)\), shell coefficients
\(\alpha_K=0.0001137(16)\),
\(\alpha_L=1.108\times10^{-5}(16)\),
\(\alpha_M=1.560\times10^{-6}(22)\),
\(\alpha_N=6.73\times10^{-8}(10)\), and
\(\alpha_{IPF}=3.61\times10^{-5}(5)\).

The displayed shell sum plus IPF central values is 0.0001625073, consistent
with the separately evaluated total at the quoted precision. This is an
internal consistency check on tabulated coefficients. It is not evidence
that NSTCC has independently predicted these coefficients.

**Important distinction:** ENSDF is an evaluated compilation. Adopted
coefficients are evaluated quantities and may be based on measured inputs,
theory, or interpolation. The NuDat/ENSDF decay comments identify the
1332-keV IPF coefficient as interpolated from theoretical values. Do not
label the IPF coefficient as a direct measurement of the pair spectrum.

Reference records:
- NNDC/ENSDF adopted (^{60}\mathrm{Ni}) levels and gammas:
  https://www.nndc.bnl.gov/ensnds/60/Ni/adopted.pdf
- NNDC/ENSDF (^{60}\mathrm{Co}\) beta-decay dataset feeding (^{60}\mathrm{Ni}):
  https://www.nndc.bnl.gov/nudat3/getdecaydataset.jsp?dsid=60co+bM+decay+%281925.28+d%29&nucleus=60NI
- ENSDF overview and distinction between adopted, reaction, and decay datasets:
  https://www.nndc.bnl.gov/ensdf/ensdf/ensdf-info.jsp
- BrIcc evaluation describes the ICC and electron-positron pair conversion coefficient databases:
  https://doi.org/10.1016/j.nima.2008.02.051

## 3. Channel-to-observable map

### 3.1 Gamma emission

**Primary observable:** a transition gamma line at the nuclear transition energy,
with detector response, recoil, Doppler effects, and calibration uncertainty
accounted for.

**Derived observables:** gamma intensity and gamma branching fraction.
Gamma-gamma coincidence is useful when the level is populated through a
known cascade, but it does not by itself identify electron conversion or IPF.

### 3.2 Electron internal conversion

**Primary observable:** discrete conversion-electron lines resolved by atomic
shell. To first order, the kinetic energy for shell \(s\) is

\[
T_{e,s}=E_\gamma-B_s-E_{\mathrm{recoil}},
\]

where \(B_s\) is the shell binding energy. The shell-resolved line yield
tests \(\alpha_s\) after correcting for detector efficiency, electron
transport, energy loss, and atomic vacancy effects.

**Correlated atomic observables:** characteristic X-rays and Auger electrons
from relaxation of the electron vacancy. Coincidence with the nuclear
transition/cascade can support assignment. These secondary emissions are
not additional nuclear decay channels.

### 3.3 Internal pair formation

**Primary observable:** a correlated electron-positron pair. The available
kinetic energy is bounded by

\[
T_{e^-}+T_{e^+}
\leq E_\gamma-2m_ec^2,
\]

with recoil and atomic/environmental energy transfers accounted for in a
complete model. The pair shares the available kinetic energy continuously;
a single monoenergetic pair line is not expected.

**Secondary observable:** positron annihilation radiation, commonly producing
511-keV photons after slowing and annihilation. A 511-keV line alone is not
a unique IPF tag because other positron sources and backgrounds can produce
annihilation radiation. Coincident detection of the pair, or a sufficiently
constrained coincidence signature, is stronger evidence.

The 1.332501-MeV transition is above the free-pair threshold
\(2m_ec^2\approx1.0219979\) MeV. Threshold permission is necessary, not a
prediction of a large IPF probability.

## 4. Scale of the Ni-60 benchmark branches

Using the central component coefficients and assuming this one transition
is the only decay route in the reduced model:

\[
D=1+\alpha_e+\alpha_\pi=1.0001625073.
\]

The implied branches are approximately:

| Channel | Coefficient relative to gamma | Fraction of all transitions |
|---|---:|---:|
| Gamma | 1 | 0.9998375 |
| Electron conversion (K+L+M+N) | 0.0001264073 | 0.0001263868 |
| Internal pair formation | 0.0000361 | 0.0000360941 |

Equivalently, per one million ideal nuclear transitions, the central values
imply about 999,837.5 gamma decays, 126.4 electron-conversion decays, and
36.1 pair-formation decays. These are expected nuclear events before
detector efficiency, acceptance, dead time, background, and analysis cuts.
They are not predicted detector counts and do not establish experimental
feasibility.

The very small non-photon branches make the benchmark a demanding
channel-resolved test. A lifetime match cannot substitute for direct
channel-resolved evidence.

## 5. Minimum evidence contract for a channel comparison

Every comparison record must keep these fields distinct:

1. **Measured:** raw or calibrated spectra/counts, coincidence conditions,
   detector configuration, efficiency/acceptance, background model, and
   uncertainty/covariance.
2. **Evaluated:** adopted level/transition values and evaluated coefficients,
   with dataset version and evaluation date.
3. **Theoretical:** model-derived rates or coefficients, assumptions,
   implementation version, and parameter provenance.
4. **Derived:** branching ratios or corrected yields computed from the above,
   with equations and uncertainty propagation.

A valid comparison must not feed a measured or evaluated quantity back into
the prediction and then call the agreement independent. For example, using
the evaluated IPF coefficient as the model's input and comparing the model's
IPF branch against the same coefficient is reproduction, not prediction.

## 6. Required next implementation steps

The next software increment should:

- expose shell-specific electron partial rates \(\lambda_{e,s}\), not only
  their sum;
- retain IPF as its own partial rate;
- define a data structure for observed channel yields with detector efficiency
  and uncertainty/covariance kept explicit;
- calculate expected detector yields only when a documented response model
  is supplied;
- reject comparisons that mix measured, evaluated, theoretical, and derived
  records without explicit provenance;
- test branch normalization and reconstruction of all partial rates;
- avoid inventing shell binding energies, spectral shapes, detector
  efficiencies, or experimental counts when no source/model supplies them.

## 7. Current model boundary

NSTCC currently predicts effective channel rates and branch fractions from
supplied reduced E2 strength, transition energy, and channel coefficients.
Its Lindblad jumps label the three channels but do not generate photon
spectra, shell-specific electron spectra, electron-positron energy sharing,
angular correlations, atomic relaxation, detector response, or material
energy deposition.

Consequently, the current implementation cannot claim to reproduce
channel-resolved spectra, directly observe IPF, or predict a detector
measurement. Those require additional physics and independently sourced
experimental data.
