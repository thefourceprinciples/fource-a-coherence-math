# NSTCC-008 — Sweep 15: Shell-resolved rates and evidence records

**Status:** implementation proposed in PR; software verification pending.

## Objective

Preserve the shell decomposition of electron conversion through the rate calculation, and represent provenance classes explicitly so measured, evaluated, theoretical, and derived values are not silently conflated.

## Implemented contract

- Electron-conversion shell coefficients are supplied as a mapping from shell label to nonnegative dimensionless alpha.
- Each shell partial rate is calculated as \(\lambda_{e,s}=\alpha_s\lambda_\gamma\).
- The aggregate electron-conversion rate is the sum of shell partial rates.
- If both shell coefficients and an aggregate electron coefficient are supplied, they must agree within a strict numerical tolerance.
- The returned shell-rate mapping is immutable.
- Existing aggregate-only callers and the legacy `alpha_ic` keyword remain supported.
- The Ni-60 benchmark now carries K/L/M/N coefficients into the actual rate result rather than retaining them only as input metadata.

## Evidence quantity record

`EvidenceQuantity` stores:
- quantity name and numeric value;
- unit and optional uncertainty;
- evidence class: `measured`, `evaluated`, `theoretical`, or `derived`;
- source locator and optional notes.

This is a typed provenance container, not an evidence-authentication service. A source locator does not establish source validity, independence, or truth. The class label records how a value is characterized in the dossier; it does not authorize claim promotion.

## Acceptance gates

1. Shell partial rates reconstruct the aggregate electron-conversion rate.
2. Inconsistent aggregate and shell inputs fail closed.
3. Invalid or empty shell mappings fail closed.
4. Returned shell-rate mappings cannot be mutated.
5. Evidence records reject non-finite values, invalid provenance classes, missing source locators, and invalid uncertainty metadata.
6. Existing aggregate channel behavior and Ni-60 half-life consistency remain unchanged.

## Scientific boundary

The K/L/M/N coefficients are evaluated ENSDF inputs. Their propagation into shell partial rates is a deterministic calculation using those coefficients; it is not a new prediction of shell coefficients and does not demonstrate direct observation of electron spectra. No electron binding energies, line shapes, atomic relaxation, detector efficiencies, or detector counts are inferred here.

**Next:** Sweep 16 should define the observation/detector-response boundary: distinguish an underlying nuclear event expectation from measured counts, require efficiency/acceptance and background inputs before predicting detector yields, and carry uncertainties/covariances without inventing missing values.
