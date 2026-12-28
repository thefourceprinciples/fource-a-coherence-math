# NSTCC Physical-Model Adequacy Audit — V1

**Status:** audit and requirements record; not a validated physical model  
**Scope:** the current six-state \(^{60}\mathrm{Ni}\) first-excited-state E2 example  
**Audit rule:** software tests, algebraic consistency, and source identity are not substitutes for physical validation.

## 1. Current implemented model

The present NSTCC implementation contains:

- A six-dimensional basis: one \(0^+, M=0\) ground state and five \(2^+, M=-2,\ldots,+2\) substates.
- A diagonal Hamiltonian with a common excited-state energy.
- Explicit rank-2 E2 tensor components constructed from a caller-supplied reduced matrix element.
- A scalar E2 radiative-rate calculation.
- A scalar non-photon rate assembled from a caller-supplied coefficient.
- A Lindblad evolution with five effective gamma jumps and five effective non-photon jumps, one per excited magnetic substate.

This is a deliberately restricted effective model. It is not a full nuclear-structure calculation, a quantized electromagnetic-field calculation, an atomic-structure calculation, or a model of a target material.

## 2. Source-pinned Ni-60 benchmark inputs

The repository's adopted-data URL resolves to the NNDC/ENSDF **Adopted Levels, Gammas** evaluation updated December 2013. It records:

| Quantity | Adopted value |
|---|---:|
| First excited level | 1332.514(4) keV |
| Spin/parity | \(2^+\) |
| Half-life | 0.735(21) ps |
| Ground-state gamma energy | 1332.501(5) keV |
| Multipolarity | E2 |
| Total listed coefficient \(\alpha\) | 0.0001625(23) |
| Listed \(B(E2)\) | 13.1(4) W.u. |

The level energy and gamma energy are distinct quantities and must remain separately represented. The adopted table attributes the gamma data to the \((^{36}\mathrm{Ar},4p\gamma)\) dataset. The half-life discussion gives a recommended value based on multiple measurements.

The independent upward strength used by the existing benchmark is from Cline et al. (1969), who report \(B(E2;0^+\rightarrow2^+)=0.0914(20)\,(e\,b)^2\) from Coulomb-excitation analysis. This is a separate measurement path from the adopted lifetime and is suitable for a cross-source consistency check, subject to the stated uncertainty and covariance limitations.

**Pinned source records**

- NNDC/ENSDF, *60Ni Adopted Levels, Gammas*, updated December 2013: https://www.nndc.bnl.gov/ensnds/60/Ni/adopted.pdf
- Cline et al. (1969), DOI: https://doi.org/10.1016/0375-9474(69)90646-0

## 3. Material finding: the non-gamma coefficient is not electron-only

The adopted ENSDF gamma table lists:

- Total coefficient \(\alpha=0.0001625(23)\).
- Shell-resolved electron-conversion contributions, including K, L, M, and N.
- A separate internal-pair-formation coefficient \(\alpha(\mathrm{IPF})=3.61(5)\times10^{-5}\).

The listed total is consistent with the electron-shell contributions plus the pair-formation contribution. The transition energy, 1332.501 keV, is above the electron-positron pair-creation threshold.

The current code passes 0.0001625 as `alpha_ic` and labels the entire resulting rate as internal conversion. That naming and channel interpretation are too broad: the adopted total non-photon coefficient includes internal pair formation as well as electron conversion.

The total decay-rate arithmetic \(\lambda_{\mathrm{total}}=\lambda_\gamma(1+\alpha)\) can still be used when \(\alpha\) is explicitly defined as the total non-photon-to-photon coefficient for this evaluated transition. But the current code must not claim that the entire non-photon branch is electron internal conversion.

**Required correction before a channel-resolved physical claim:**

1. Represent electron internal conversion and internal pair formation as distinct channels.
2. Preserve shell-resolved electron-conversion data where available.
3. Keep the evaluated total coefficient as a consistency constraint, not as a substitute for the channel decomposition.
4. Use unambiguous names such as `alpha_electron_conversion`, `alpha_pair_formation`, and `alpha_non_gamma_total`.
5. Record the evaluation vintage and the coefficient's definition with every benchmark input.

Reference: the NNDC/ENSDF table on page 15 of the linked evaluation lists the E2 transition, total coefficient, shell coefficients, and IPF coefficient. The BrIcc documentation describes calculation of shell-resolved conversion coefficients from atomic number, transition energy, and multipolarity: https://www-nds.iaea.org/workshops/smr1939/Codes/ENSDF_Codes/Linux/bricc/BrIccV22Manual.pdf

## 4. Magnetic substates and radiation channels

The five \(M\) substates are magnetic substates of one \(J=2\) level, not five separate nuclear energy levels. Their common energy is an isolated, field-free approximation.

The E2 tensor implementation encodes angular-momentum matrix elements through a Wigner–Eckart convention. The open-system convenience constructor instead uses effective rank-one jumps from each excited substate to the ground state. This is adequate for testing equal total population-decay rates in the restricted model.

It does **not** resolve:

- Photon direction and polarization.
- Angular distributions and alignment-dependent observables.
- Coupling to explicit photon field modes.
- Atomic-electron partial waves or shell-specific electron angular distributions.
- Recoil and correlations between emitted radiation and the residual atom.

These omissions do not invalidate the limited population-decay test, but they prevent interpreting the current jumps as a complete radiation measurement model.

## 5. Atomic and environmental assumptions

Electron internal conversion depends on the nuclear transition and the electronic environment. Shell occupancy, atomic charge state, orbital binding energies, and the adopted atomic-wavefunction treatment matter. The BrIcc reference explicitly treats conversion coefficients as calculated quantities with stated atomic and nuclear inputs.

The current scalar coefficient does not model changes caused by:

- Ionization or non-neutral charge state.
- Vacancies or excited electronic configurations.
- Chemical bonding or host-material effects.
- Time-dependent atomic relaxation after conversion.
- Electron transport, energy deposition, or secondary radiation.

These factors must be included only when the intended experiment or application requires them, but their absence must remain explicit.

## 6. Other present model boundaries

The current model also omits:

- Other nuclear levels and competing gamma transitions.
- Feeding and cascade population from higher states.
- Nuclear recoil and finite-mass kinematics.
- External fields or interactions that split magnetic substates.
- Explicit atom-plus-nucleus joint dynamics.
- Material-level energy transport, heat, radiation damage, and reaction chemistry.

Consequently, the current implementation cannot predict material transmutation, pollutant remediation, or net energy/environmental benefit. It models a narrow nuclear-state decay problem.

## 7. Evidence and verification classification

| Layer | Current position |
|---|---|
| Mathematical conventions | Explicitly encoded and unit-tested |
| Numerical solver | Restricted interaction-picture RK4; conditional dissipative stability |
| Independent analytical solver comparison | Added in Sweep 11; CI result must be recorded separately |
| Adopted Ni-60 input provenance | Pinned to NNDC/ENSDF December 2013 evaluation |
| Cross-source lifetime consistency | Implemented using independent Coulomb-excitation strength |
| Electron-conversion vs pair-formation separation | **Not implemented; required correction** |
| Angular-resolved radiation | Not implemented |
| Atomic/environment coupling | Not implemented |
| Prediction of a new physical observable | Not established |
| Fource-A improvement over conventional baseline | Not tested |

A passing CI run validates software behavior against its tests. It does not validate the adopted data, omitted physical processes, or an application claim.

## 8. Next implementation gates

1. Correct the decay-channel taxonomy: electron conversion, internal pair formation, and total non-photon decay.
2. Add tests that reconstruct the ENSDF total coefficient from its separately reported contributions within quoted rounding/uncertainty.
3. Pin exact data source, evaluation date, units, uncertainty, and channel definition in machine-readable benchmark metadata.
4. Add an independent source comparison for the conversion and pair-formation coefficients; do not treat BrIcc output and ENSDF values as independent if ENSDF adopted them from BrIcc.
5. Decide whether the next model is an isolated-nucleus population model, an angular-resolved radiation model, or an atom+nucleus model. Do not expand all three at once.

## 9. Audit conclusion

The existing six-state model is a useful conventional baseline for a single E2 transition's state bookkeeping and effective population decay. The source-pinned benchmark is coherent at the level of the adopted evaluation and the independent Coulomb-excitation strength.

The audit found one concrete semantic/modeling defect: the code labels the full ENSDF non-photon coefficient as internal conversion even though the evaluation reports an internal-pair-formation contribution separately. This should be corrected before channel-resolved conclusions are drawn.

No new nuclear mechanism, transmutation pathway, or Fource-A physical advantage is established by this audit.


## Sweep 13 implementation: channel-resolved decay

The scalar non-photon coefficient is no longer assigned wholly to electron
internal conversion. The Ni-60 benchmark now preserves the ENSDF components:

- Electron conversion: K = 0.0001137, L = 0.00001108,
  M = 0.000001560, N = 0.0000000673.
- Internal pair formation (IPF): 0.0000361.
- Sum of listed components: 0.0001625073.
- Separately evaluated aggregate coefficient: 0.0001625(23).

The small central-value difference is consistent with the displayed
rounding. The aggregate uncertainty is retained as a single evaluated input;
component uncertainties are not combined as independent because their
covariance/systematic relationships are not available in this implementation.

The rate model now exposes gamma, electron-conversion, and pair-formation
rates and branching fractions independently. The Ni-60 effective Lindblad
constructor likewise returns three separately ordered groups of five jumps.
Internal pair formation is rejected below the 1.0219979 MeV kinematic
threshold. These remain effective channel rates, not resolved electron,
positron, atomic-vacancy, or photon-field dynamics.

The benchmark continues to be a cross-source consistency check, not a full
physical validation or a model of material transmutation.
