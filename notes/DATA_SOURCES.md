# Data sources — verification notes (checked 2026-12-08, from this machine)

Every source below was probed directly: reachability, licence, and contents.
Rule applied throughout: a source is used only if its licence clearly permits
free use and redistribution of a derived tool, and it is downloadable from
this machine with no payment, subscription, account, or API key.

## USED

### DrugCentral — USED (the sole data source in v1)
- Home: https://drugcentral.org — University of New Mexico (Ursu et al.,
  *Nucleic Acids Research* 2017; 2021/2023 updates).
- Licence: **Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0)**.
  The site's "License" page (https://drugcentral.org/privacy) links to
  https://creativecommons.org/licenses/by-sa/4.0/legalcode . Verified
  2026-12-08.
- Access: public download page (https://drugcentral.org/download) plus a free
  public API (https://api.drugcentral.org, OpenAPI spec at /openapi.json).
  No key or account. API reported dbversion 56, dated 2026-09-02, on fetch day.
- What it contains (and what we take):
  - `structures` — one row per drug substance: INN name, SMILES, InChIKey,
    molecular formula/weight, CAS number, label counts.
  - `synonyms` — generic/brand/research-code names per substance.
  - `drug.target.interaction.tsv` (bulk file, download page) — curated
    drug–target interactions with mechanism-of-action (MOA) flags and
    action types (inhibitor, agonist, antagonist, …), sourced from ChEMBL,
    DrugBank-derived WOMBAT-PK, and literature curation. 22,364 data rows.
  - `omop_relationship` — drug ↔ condition relationships extracted from FDA
    drug labels, typed `indication`, `contraindication`, `off-label use`,
    with SNOMED/UMLS concept names. This is the indication layer.
  - `faers` — drug ↔ adverse-event pairs from FDA FAERS with
    log-likelihood-ratio statistics (signal strength). This is the
    side-effect layer (post-marketing reports, not label rates).
  - `struct2atc` — ATC codes per drug (therapeutic class context).
  - Approval lists (static CSVs on the download page): FDA-approved struct
    ids (`FDA_Approved.csv`, 2,330 entries) and FDA+EMA+PMDA list.
- Why it suffices alone: it is the smallest single source that carries all
  four layers the tool needs — drugs, targets/mechanisms, labelled
  indications, and adverse-event signals — under one clear licence.

## VERIFIED BUT NOT USED

### ChEMBL (release 37) — verified, not used
- https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/
- Licence: **CC BY-SA 3.0** (stated on https://www.ebi.ac.uk/chembl/about).
- Reachable; the SQLite dump is 5.76 GB. Not used: DrugCentral's target file
  already integrates ChEMBL-sourced bioactivity, and adding a second,
  overlapping source would double the build for little gain in v1.

### Open Targets Platform — verified, not used
- https://platform.opentargets.org/downloads ; docs licence page
  https://platform-docs.opentargets.org/licence
- Licence: **CC0 1.0** for Platform data.
- Reachable. Not used in v1: its data ships as large Parquet files needing
  extra dependencies (pyarrow), and DrugCentral already covers the query
  shapes. A good candidate enrichment for a later version (genetics-backed
  target–disease associations).

### PubChem — verified as available, not used
- https://pubchem.ncbi.nlm.nih.gov — US NLM/NIH; data effectively public
  domain (US government work); PUG-REST API needs no key.
- Not used in v1: DrugCentral already provides structures/SMILES/InChIKey,
  so PubChem would only duplicate the structure layer.

## DROPPED

### RepoDB — DROPPED (access not clean)
- The canonical GitHub repository (assuntadore/repoDB) returned 404 from
  this machine on 2026-12-08 and https://repodb.org did not load. A curated
  drug–disease validation set would have been valuable, but a source that
  cannot be cleanly reached and whose licence cannot be inspected fails the
  house rule. Dropped, with the reason recorded.

### DrugBank — DROPPED (licence)
- DrugBank's full data requires an account; the free academic licence
  forbids redistribution and commercial use, and the openly downloadable
  subsets are minimal (vocabulary only). Fails the "clearly permits free
  use and redistribution" test. Dropped.

### SIDER — not pursued
- Side-effect data in DrugCentral's FAERS layer covers the same need under
  a licence already verified, so SIDER (whose terms distinguish academic
  from other use) was not needed and not used.
