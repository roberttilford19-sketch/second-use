# Verification record — 2026-12-08

Data: DrugCentral via its public API, dbversion 56 (2026-09-02), fetched
2026-12-08 with `tool/fetch_drugcentral.py`, plus the bulk
`drug.target.interaction.tsv.gz` and `FDA_Approved.csv` from the DrugCentral
download page. Database built with `tool/second_use.py build`:

- drugs (structures): 5,116
- synonyms: 23,742
- FDA-approved struct ids: 2,331
- curated target interactions: 22,364
- drug–condition relationship rows (indication / contraindication /
  off-label use): 42,511
- adverse-event rows (FAERS, PT level): 473,349
- ATC rows: 5,430

## Query 1 — disease-first: `disease "rheumatoid arthritis"`
Full output: `disease_rheumatoid_arthritis.txt` (+ `.html`).

Headline results:
- Matched condition "Rheumatoid arthritis" (76 labelled drugs; the tool
  disclosed the two other name matches and chose the largest).
- Labelled drugs returned include the expected pharmacology: NSAIDs,
  corticosteroids, methotrexate, TNF blockers (etanercept, adalimumab,
  infliximab, golimumab, certolizumab), JAK inhibitors (baricitinib,
  tofacitinib, upadacitinib, filgotinib, peficitinib), abatacept,
  rituximab, tocilizumab/sarilumab.
- Target signature is coherent: PTGS2 (26 labelled drugs), PTGS1 (25),
  NR3C1 (14), TNF (7), JAK1/2/3 and TYK2 (5 each).
- Related conditions returned: osteoarthritis, ankylosing spondylitis,
  juvenile rheumatoid arthritis, Crohn's disease, psoriatic arthropathy —
  all genuinely adjacent to RA in practice.
- Top candidates (suggestions only): sunitinib (score 120, 24% of
  signature), midostaurin (118), fostamatinib (111 — a drug that was in
  fact trialled in rheumatoid arthritis), fedratinib (106), ruxolitinib
  (88 — a JAK inhibitor approved for other diseases). The list is headed
  by broad kinase inhibitors; see Limitations.

## Query 2 — drug-first: `drug "sildenafil"`
Full output: `drug_sildenafil.txt` (+ `.html`).

Headline results:
- Identity resolved correctly: C22H30N6O4S, MW 474.58, CAS 139755-83-2,
  InChIKey BNRNXUUZRGQAQC-UHFFFAOYSA-N, ATC G04BE03, synonyms include
  Revatio.
- Mechanism target correctly identified: PDE5A, mechanism-of-action,
  INHIBITOR, strongest activity IC50 value 9.0 (−log scale as recorded),
  within a wider phosphodiesterase-family binding profile.
- Labelled indications: Impotence and Pulmonary arterial hypertension —
  i.e., the data itself contains sildenafil's famous real-world second
  use (developed for angina, approved first for erectile dysfunction,
  then for PAH).
- 26 recorded contraindications returned.
- Strongest FAERS signals are headed by the treated population's own
  conditions (pulmonary arterial hypertension, dyspnoea, right
  ventricular failure, death) — see Limitations on confounding by
  indication; genuine known effects (headache, flushing, nasal
  congestion) also appear.
- Candidate other indications are a mixed bag: a cardiovascular cluster
  (hypertensive disorder, chronic heart failure, cerebral ischemia,
  peripheral vascular disease) that is pharmacologically adjacent to a
  vasodilator, alongside noise driven by weak PDE-family and KCNH2
  binding (tinea pedis, nasal discharge). Recorded here as-is: the
  method proposes; it does not discriminate well at this strength of
  overlap. That is exactly why every candidate is labelled a
  computational suggestion.

## Limitations observed during verification (also in README)
1. **Promiscuity bias.** Raw overlap scores reward drugs with many
   recorded targets (broad kinase inhibitors, JAK inhibitors with large
   screening panels). Scores are shown with the shared targets named so
   a reader can judge; a future version should normalise by a drug's
   total target count.
2. **Confounding by indication in FAERS.** Spontaneous-report signals
   reflect the diseases of the people taking the drug, not only the
   drug's effects. Signals are associations, never proven side effects.
3. **Label-derived indications.** Indications come from FDA labels via
   DrugCentral's OMOP mapping; wording is label wording (e.g.
   "Impotence"), coverage varies by drug age and label quality, and
   absence of an indication in the data is not proof of absence in the
   world.
4. **Target data is literature/ChEMBL-curated binding**, including
   weak and in-vitro-only interactions; a shared target is a reason to
   look, not a reason to conclude.
5. The static `FDA+EMA+PMDA_Approved.csv` on the download page appeared
   truncated (2.9 KB) on fetch day and was **not** used; approval status
   uses DrugCentral's FDA list only.
