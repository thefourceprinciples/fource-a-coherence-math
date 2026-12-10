# Preprint, DOI & Archival Release Checklist

**Repository:** `thefourceprinciples/fource-a-coherence-math`  
**Version Anchor:** `v0.1.0` (`CITATION.cff` & `PROVENANCE.sha256`)  
**Scope:** Archiving the Python verification engine, MATH 240 textbook, and Preprints I–III for permanent citation and peer review.

---

## 1. Pre-Release Repository Verification
Before minting a permanent DOI or uploading preprints, confirm that every automated check is green on `main`:

- [ ] **CI Test Suite (`pytest`):** All 26/26 unit, falsification, and benchmark tests pass in `.github/workflows/ci.yml`.
- [ ] **Cryptographic Manifest:** `PROVENANCE.sha256` is up to date with the latest `main` commit hash.
- [ ] **LaTeX Preprint PDFs:** Download `FOURCE_PREPRINT_PDFS.zip` from the latest **Build Preprint PDFs** workflow run in the **Actions** tab and visually inspect `PAPER_01_PREPRINT.pdf`, `PAPER_02_PREPRINT.pdf`, and `PAPER_03_PREPRINT.pdf`.
- [ ] **Live Interactive Playground:** Verify `thefourceprinciples.github.io/fource-a-coherence-math/` loads cleanly and all three interactive panels ($\star_K$, tropical $A^*$, and sheaf gluing) respond as expected.

---

## 2. Minting a Permanent Software & Data DOI via Zenodo
Zenodo (operated by CERN) integrates directly with GitHub to mint a permanent, citable DOI every time you publish a GitHub Release:

1. **Link GitHub to Zenodo:**
   - Sign in at `zenodo.org` using your GitHub account.
   - Navigate to **Account → GitHub** in the Zenodo top-right menu.
   - Toggle the switch **ON** next to `thefourceprinciples/fource-a-coherence-math`.
2. **Create a GitHub Release (`v0.1.0`):**
   - On your GitHub repository main page, click **Releases** (right sidebar) → **Draft a new release**.
   - Click **Choose a tag**, type **`v0.1.0`**, and select **Create new tag: v0.1.0 on publish**.
   - Set Release Title: **`v0.1.0 — Coherence Mathematics (Fource-A) Core Engine, MATH 240 Curriculum & Preprints I–III`**.
   - Attach the compiled PDFs (`PAPER_01_PREPRINT.pdf`, `PAPER_02_PREPRINT.pdf`, `PAPER_03_PREPRINT.pdf`) directly to the release binaries.
   - Click **Publish release**.
3. **Record Your DOI:**
   - Within ~60 seconds, Zenodo automatically archives the tagged snapshot (reading `CITATION.cff` for author and title metadata) and mints a permanent DOI (`10.5281/zenodo.XXXXXXX`).
   - Add the Zenodo DOI badge to `README.md` and `CITATION.cff`.

---

## 3. Timestamping Preregistration on Open Science Framework (OSF)
To lock in priority and falsification criteria **F1–F6** before external benchmark sweeps:

1. Create a new project on `osf.io` titled **`Constrained Relational Persistence (Fource-A)`**.
2. Upload the frozen `PROVENANCE.sha256` manifest, `docs/FOURCE_KILL_BOX.md`, `docs/PAPER_02_BENCHMARKS.md`, and `docs/CALIBRATION_AUDIT_LOG.md`.
3. Click **Registrations → New Registration → Open-Ended Registration** to generate an immutable, timestamped OSF registry URL.

---

## 4. Submitting Preprints I–III to arXiv / Journals
Each `.tex` file in `paper/` is self-contained with zero external image dependencies, making arXiv submission straightforward:

1. **Preprint Sequence:**
   - **Paper I (`paper/PAPER_01_PREPRINT.tex`):** Submit to `math.CT` (Category Theory) or `physics.class-ph` / `cond-mat.stat-mech` (cross-listed with `math-ph`).
   - **Paper II (`paper/PAPER_02_PREPRINT.tex`):** Submit to `nlin.AO` (Adaptation and Self-Organizing Systems) or `physics.comp-ph`.
   - **Paper III (`paper/PAPER_03_PREPRINT.tex`):** Submit to `physics.hist-ph` (History and Philosophy of Physics) or *Foundations of Physics* / *Synthese*.
2. **Submission Package:** Upload the single `.tex` source file (arXiv compiles `.tex` directly using TeX Live) and include your Zenodo DOI and GitHub repository URL in the arXiv comments field.
