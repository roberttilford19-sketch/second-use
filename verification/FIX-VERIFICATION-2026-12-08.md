# Fix verification — Second Use, 2026-12-08

**Order:** Robert Tilford, 2026-12-08 ~18:53 CST ("fix it like right now").
**Scope:** local build only. Nothing pushed; landing the fixes is a separate ruling.
**Method:** every defect was reproduced against the pre-fix build first, then
fixed in `tool/second_use.py`, the database was rebuilt (build counts identical
to the original record: 5,116 drugs · 23,742 synonyms · 2,331 approved ·
22,364 target interactions · 42,511 indication rows · 473,349 FAERS rows ·
5,430 ATC rows), and the shark battery's failing cases plus the original
verification queries were re-run.

## 1. Empty / whitespace / `%` queries — FIXED

*Before:* `disease ""`, `disease "   "`, `disease "%"` all printed a full
report on Hypertensive disorder (exit 0); `drug ""` and `drug "%"` printed a
full profile of an arbitrary drug (exit 0).
*Fix:* a `check_query` gate refuses any query that is empty after stripping
or contains no letters or digits, with an explanation and exit 1; and all
LIKE patterns are now escaped (`ESCAPE '\'`) so `%` and `_` in a longer
query match literally.
*After:* all six junk inputs refuse honestly (exit 1, no report).
`disease "100%"` is treated literally and returns the clean no-match report.

## 2. Score normalisation — FIXED, with a stated trade-off

*Before:* hypertension's #1 candidate was clotrimazole (raw 236) — panel
breadth winning.
*Fix:* candidates (now requiring ≥2 shared signature targets) are ranked by
raw overlap ÷ the drug's total recorded target count. Raw overlap, % of
signature, and shared/recorded target counts are printed for every
candidate, and the ten largest absolute overlaps outside the ranking are
named with their normalised ranks, so nothing the normalisation set aside
is hidden.
*After:* hypertension's top candidate is salbutamol (normalised 18.50);
clotrimazole sits at normalised rank 273, astemizole at 237 — both visible
only in the transparency note. **Trade-off, stated plainly:** under *any*
ranking that divides by total target count, RA's fostamatinib (263 recorded
targets) and ruxolitinib (139) cannot reach the printed top 15 — the
normalised score at that boundary is ≈14 against their 0.42 and 0.63.
They therefore surface in the report's transparency note (raw overlaps 111
and 88, ranks 3rd and 9th by raw overlap) rather than in the ranked list.
The regression requirement (both drugs still surface in the RA report) is
met on the page, but a reader should know they no longer sit in the
numbered ranking. If Robert wants them back in the ranking itself, the
normalisation exponent or a two-key sort is a design ruling for him.

## 3. Inexact condition matches — FIXED

*Before:* `disease "alopecia"` reported Alopecia areata (largest match);
minoxidil appeared nowhere in the report.
*Fix:* an exact condition-name match now always wins; when the chosen
condition is not the exact name, a prominent "NOTE — NO EXACT MATCH" banner
states that the reported condition is a different condition, names it, and
lists the alternatives.
*After:* `disease "alopecia"` reports **Alopecia**, with minoxidil in the
labelled list. `disease "cancer"` and `disease "infection"` carry the
NO EXACT MATCH banner naming Non-small cell lung cancer / skin infection
as the different conditions actually reported.

## 4a. Brand names — FIXED

*Before:* `drug "Viagra"` → "No drug found" (exit 1).
*Fix:* a verified brand→generic supplement (each pair checked against the
built database: brand absent from synonyms, generic present as a drug):
Viagra→sildenafil, Lipitor→atorvastatin, Zoloft→sertraline, Advil→ibuprofen,
Tylenol→paracetamol, Nexium→esomeprazole, Prilosec→omeprazole,
Zyrtec→cetirizine, Plavix→clopidogrel, Coumadin→warfarin, Lasix→furosemide,
Ritalin→methylphenidate. A brand lookup prints a note naming the generic
record it reports.
*After:* `drug "Viagra"` prints the brand note and the full sildenafil
profile (exit 0). Propecia→finasteride and Rogaine→minoxidil (data synonyms)
still resolve; partial drug matches now also print an honesty note.

## 4b. Withdrawn / off-market drugs — FIXED where the data marks them

*Before:* candidates were offered under the unqualified banner
"FDA-approved drugs"; astemizole (withdrawn 1999) appeared under it.
*Fix:* the build now ingests DrugCentral's structures `status` field. The
candidate banner reads "Drugs on DrugCentral's FDA approval list (a
HISTORICAL list)", and any substance whose status is OFM is flagged
"⚠ OFF-MARKET (DrugCentral status OFM)" in candidate lists and in its
profile. Spot evidence for reading OFM as off-market: every known
withdrawn drug tested is OFM (rofecoxib, cerivastatin, sibutramine,
cisapride, valdecoxib, trovafloxacin, troglitazone, pemoline,
grepafloxacin, sparfloxacin, phenylpropanolamine — 11/11); ten famous
marketed drugs are all OFP, none OFM; a random sample of OFM substances
was all discontinued products. 426 of the 2,331 listed substances are OFM.
*Limitation, not hidden:* **astemizole itself carries status '' (unmarked)
in DrugCentral**, as do terfenadine, mibefradil and dexfenfluramine. It is
therefore covered by the qualified banner but carries no individual flag —
the data does not mark it, and this tool flags only what the data marks.
*After:* `drug "rofecoxib"` shows the ⚠ OFF-MARKET flag; RA's candidate
list flags carprofen and suprofen; hypertension's banner is qualified.

## 4c. Broad-query narrowing — FIXED (by the §3 banner)

"cancer" (85 matches) and "infection" (239) now open with the NO EXACT
MATCH banner naming the condition actually reported, the match count, and
the alternatives, instead of a two-line aside.

## 4d. Protein complexes — FIXED

*Before:* metformin's mechanism target printed as a raw 51-gene
pipe-joined string.
*Fix:* a label formatter renders pipe-joined accessions as complexes:
short ones as "A + B (protein complex)", long ones under their recorded
target name with a protein count.
*After:* metformin prints "Mitochondrial complex I (NADH dehydrogenase)
(complex of 50 proteins)"; minoxidil's channel prints "Sulfonylurea
receptor 2, Kir6.2 (complex of 2 proteins)".

## 4e. Silent truncation at 15 — FIXED

The signature list now ends "… and N more signature targets not shown"
(haemangioma: 6 more); candidate lists state "(Top 15 of M candidates
shown)"; drug-profile candidate indications state "(Top 10 of N shown)";
synonym lists append "(+N more recorded)".

## Regression checks

- `disease "rheumatoid arthritis"` — exit 0; fostamatinib and ruxolitinib
  both surface (see §2 trade-off); labelled pharmacology unchanged.
- `drug "sildenafil"` — exit 0; labelled indications still include
  Pulmonary arterial hypertension (its real second use); HTML output
  (`--html`) verified working.
- Clean refusals preserved: misspellings (`sildenifil`, exit 1),
  symptoms with no condition (`blindness`), nonsense names.
- `disease "fever"` still reports the exact condition Fever;
  `drug "acetaminophen"` still resolves to the paracetamol record.

*End of record. Fixes are local; the public repo still carries the
pre-fix build until Robert rules on landing them.*
