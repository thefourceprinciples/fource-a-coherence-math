# NSTCC Sweep 031 — Density information retention

## Scope
Analytical audit of the existing six-state effective model only. No new physical mechanism, data, or model is introduced. Source: `src/nstcc/open_system.py` and `src/nstcc/states.py`.

## Result
The canonical constructor supplies separate rank-one jumps from each excited substate to the ground state, with the same rate for every substate in each channel. Let Gamma be the sum of the three supplied channel rates. In the interaction picture the excited block obeys d(rho_ee)/dt = -Gamma rho_ee. Ground population increases at Gamma times the total excited population. Ground–excited coherences decay at Gamma/2. These are analytical consequences of the implemented generator, not new measurements.

Consequently, for finite time and finite Gamma, the excited block is scaled by exp(-Gamma t), rather than immediately replaced by its trace. Its normalized shape is retained when its trace is nonzero. The Schrödinger-picture diagonal phases can rotate coherences. At long times for positive Gamma the excited population vanishes; the limiting ground state does not retain the initial excited-block distinctions. The ground population alone cannot reconstruct them.

## Boundaries
This conclusion applies to the effective equal-rate, independent-jump model, not arbitrary collapse operators. The numerical solver uses RK4 and physicality checks; the exponential expressions describe the exact generator, not a claim of exact numerical integration. The unpolarized constructor starts with an incoherent equal mixture, so it does not itself demonstrate substate discrimination. No new predictive advantage, transmutation mechanism, or experimental validation is established.

## Disposition
Retaining the density matrix can preserve distinctions during evolution that an aggregate population omits. Whether those distinctions affect an observable in the existing workflow remains unestablished. Keep this as an analytical audit, not a promoted physical claim.
