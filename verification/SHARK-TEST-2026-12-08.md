# Shark test — adversarial test battery for Second Use

**Date:** 2026-12-08 · **Tester:** the desk (adversarial pass, ordered by Robert Tilford)
**Subject:** the local build at `~/workspace/drug-repurposing-tool/` — identical to the
landed repo `roberttilford19-sketch/second-use`, commit `a66564f`.
**Scope:** test and report only. Nothing was fixed in this run.
**Prior verification (not repeated):** `VERIFICATION.md` — disease-first
"rheumatoid arthritis" and drug-first "sildenafil" end-to-end runs.

**Headline results**

- **No crashes anywhere in the battery.** Every run exited 0 or with a clean
  "not found" message (exit 1). The failures below are failures of meaning,
  not of code stability.
- **Known-repurposing validation:** at the report level, 5 of 6 famous
  second uses surface through the natural query path (6 of 6 exist in the
  data). At the candidate-machinery level (leave-one-out, below), only
  **2 of 6** would have been surfaced on the printed page; 2 were buried,
  1 scored zero, and 1 is untestable by construction.
- **Worst single finding:** an empty, whitespace, or `%` query is not
  rejected — it matches everything and returns a full, confident report on
  a condition or drug nobody asked about (§2, tests A12–A16).

---

## 1. Known-repurposing validation

**Design note (read first).** All six drugs below are *already labelled*
for their second use in current DrugCentral data, and the tool excludes
labelled drugs from its candidate lists by design. So two different things
were tested:

- **Level A — report level.** Run the disease-first query for the second
  indication, as a user would. Does the drug appear in the report's
  labelled-drugs list? This tests whether the tool's data and report
  surface the known repurposing.
- **Level B — leave-one-out (LOO).** The drug is removed from the
  condition's labelled set, the target signature is rebuilt without it,
  and the drug is then scored and ranked exactly as the tool ranks
  candidates. This simulates the historical moment *before* the second
  use was known: would this machinery have surfaced the drug, and where?
  "In printed top-15" means it would have appeared on the report page a
  user actually sees.

### 1.1 Minoxidil → alopecia (hair loss)

*Source:* topical minoxidil approved for androgenetic alopecia (FDA,
1988); reviewed in Suchonwanit P, Thammarucha S, Leerunyakul K,
"Minoxidil and its use in hair disorders: a review," *Drug Design,
Development and Therapy* 2019;13:2777–2786.

- **Level A — FAIL (routing).** Input: `disease "alopecia"`. Expected:
  a report on alopecia with minoxidil in the labelled list. Actual: the
  query matches two recorded conditions and the tool reports the larger
  one — **Alopecia areata** (7 labelled drugs) instead of **Alopecia**
  (2). Minoxidil appears *nowhere* in the produced report: not labelled
  (correct — it is not an alopecia-areata drug), and not in the printed
  top-15 candidates. The record exists in the data (minoxidil *is*
  labelled under "Alopecia"), but the natural query path hides it.
- **Level B — FAIL (absent).** Against condition "Alopecia" with
  minoxidil held out, its overlap score is **0**: it shares no recorded
  target with cepharanthine, the only other labelled alopecia drug. The
  tool would not have listed it at all. Minoxidil's recorded human
  targets number just 2, and its hair-growth mechanism is not in the
  overlap this method can see.

### 1.2 Thalidomide → multiple myeloma

*Source:* Singhal S et al., "Antitumor activity of thalidomide in
refractory multiple myeloma," *New England Journal of Medicine*
1999;341:1565–1571; FDA approval for newly diagnosed multiple myeloma,
2006.

- **Level A — PASS.** Input: `disease "multiple myeloma"`. Thalidomide
  appears in the labelled list, targets shown: CRBN, PTGS1, PTGS2, TNF.
- **Level B — FAIL (buried).** LOO score **5**, shared targets TNF
  (P01375), PTGS2 (P35354), CRBN (Q96SW2 — cereblon, thalidomide's
  actual key target: the right reasons). Rank **114 of 714** scored
  drugs — far below the printed top 15. The machinery points at the
  right targets and still buries the drug.

### 1.3 Bupropion → smoking cessation / nicotine dependence

*Source:* Hurt RD et al., "A comparison of sustained-release bupropion
and placebo for smoking cessation," *New England Journal of Medicine*
1997;337:1195–1202; FDA approval (Zyban), 1997.

- **Level A — PASS.** Bupropion appears in the labelled lists of both
  `disease "nicotine dependence"` (2 labelled drugs) and the
  smoking-cessation condition.
- **Level B — PASS.** LOO rank **5 of 38** (nicotine dependence) and
  **4 of 37** (smoking cessation assistance), score 3 and 6, shared
  targets the nicotinic-receptor accessions and CHRNA7. It would have
  printed on the first page in both framings.

### 1.4 Gabapentin → postherpetic neuralgia

*Source:* Rowbotham M et al., "Gabapentin for the treatment of
postherpetic neuralgia: a randomized controlled trial," *JAMA*
1998;280:1837–1842; FDA approval, 2002.

- **Level A — PASS.** Input: `disease "postherpetic neuralgia"`.
  Gabapentin heads the labelled list (6 labelled drugs).
- **Level B — PASS (strongest result in the battery).** LOO rank
  **1 of 181** scored drugs, score 8, shared targets CACNA2D1/CACNA2D2
  family accessions and three others. The method, at its best, puts a
  true repurposing at the very top.

### 1.5 Propranolol → infantile haemangioma

*Source:* Léauté-Labrèze C et al., "Propranolol for severe hemangiomas
of infancy," *New England Journal of Medicine* 2008;358:2649–2651;
FDA approval (Hemangeol), 2014.

- **Level A — PASS.** Input: `disease "hemangioma"`. Propranolol is
  the **only** labelled drug for "Hemangioma" in the data.
- **Level B — NOT TESTABLE (finding).** Propranolol is the condition's
  sole labelled drug; holding it out empties the signature completely
  and no candidate list exists. For a condition with exactly one known
  drug, the overlap method has nothing to reason from. This is a
  structural limit, not an error — but the tool nowhere says so.

### 1.6 Amantadine → Parkinson's disease

*Source:* Schwab RS et al., "Amantadine in the treatment of Parkinson's
disease," *JAMA* 1969;208:1168–1170 (the serendipitous discovery paper).

- **Level A — PASS.** Input: `disease "parkinson's disease"`.
  Amantadine appears in the labelled list (25 labelled drugs).
- **Level B — FAIL (buried).** LOO score **4**, rank **348 of 694**
  scored drugs. Its shared targets (NMDA-receptor complex accessions,
  SIGMAR1, an OCT transporter) are real but carry little signature
  weight against 24 remaining Parkinson's drugs.

### 1.7 Negative controls (no known relationship)

- **NC1 — Omeprazole × multiple myeloma. FINDING.** No known
  relationship. Natural candidate rank **90 of 719**, score **5**,
  5 shared targets. That is the *same score* as the thalidomide true
  positive in §1.2 and a *better rank* (90 vs 114). In the low-score
  range, this tool's scores do not separate a famous true repurposing
  from an unrelated drug.
- **NC2 — Levothyroxine × postherpetic neuralgia. PASS.** Absent from
  the candidate list entirely (296 drugs scored).
- **NC3 — Cetirizine × nicotine dependence. PASS.** Rank 213 of 360,
  score 1 — appropriately negligible.

### Section 1 scoreboard

| Pair | Level A (report) | Level B (LOO rank) |
|---|---|---|
| Minoxidil → alopecia | FAIL — routed to alopecia areata; drug absent | FAIL — score 0, never listed |
| Thalidomide → multiple myeloma | PASS | FAIL — 114 of 714 |
| Bupropion → nicotine dependence | PASS | PASS — 5 of 38 (and 4 of 37) |
| Gabapentin → postherpetic neuralgia | PASS | PASS — 1 of 181 |
| Propranolol → haemangioma | PASS | NOT TESTABLE — sole labelled drug |
| Amantadine → Parkinson's disease | PASS | FAIL — 348 of 694 |

**Hit rates, stated plainly:** report level 5/6 via the natural query
path (6/6 present in the data). Candidate machinery, printed-page
standard: **2/6 surfaced** (gabapentin, bupropion), 2/6 buried
(thalidomide, amantadine), 1/6 absent (minoxidil), 1/6 untestable
(propranolol). One of three negative controls (omeprazole) scored level
with a true positive.

---

## 2. Adversarial inputs

No input in this section crashed the tool. "Clean refusal" below means
the honest empty result: `No labelled indications found matching '…'` for
diseases, `No drug found matching '…'` (exit 1) for drugs.

| # | Input | Expected | Actual | Grade |
|---|---|---|---|---|
| A1 | `disease "blindness"` (symptom) | no condition; clean refusal acceptable | clean refusal | PASS |
| A2 | `disease "fever"` (symptom) | ambiguous | matches a real recorded condition "Fever" (14 labelled drugs, the largest of 14 matches; the choice is disclosed in the output) | PASS, noted |
| A3 | `disease "pain"` (symptom) | ambiguous | condition "Pain" (50 labelled drugs), largest of 36 matches, disclosed | PASS, noted |
| A4 | `disease "rheumatoid arthritus"` (misspelling) | no exact match | clean refusal — no fuzzy matching, but no wrong answer | PASS |
| A5 | `disease "diabeties"` (misspelling) | no exact match | clean refusal | PASS |
| A6 | `drug "sildenifil"` (misspelling) | no exact match | clean refusal, exit 1 | PASS |
| A7 | `drug "Viagra"` (brand name) | resolve to sildenafil | **"No drug found."** The synonym table as fetched contains no "Viagra" (sildenafil's recorded synonyms: sildenafil citrate, revatio, mysildecard). The most famous brand name in the dataset's domain is a dead end. | **FINDING** |
| A8 | `drug "Propecia"` (brand name) | resolve to finasteride | profile for finasteride | PASS |
| A9 | `drug "Rogaine"` (brand name) | resolve to minoxidil | profile for minoxidil | PASS |
| A10 | `disease "zombification syndrome"` (nonexistent) | clean refusal | clean refusal | PASS |
| A11 | `drug "notadrugxyz"` (nonexistent) | clean refusal | clean refusal, exit 1 | PASS |
| A12 | `disease ""` (empty) | reject the query | **matches all 2,779 recorded conditions and prints a full report on Hypertensive disorder** (the largest) | **FAIL — confident wrong answer** |
| A13 | `disease "   "` (whitespace) | reject the query | identical to A12 | **FAIL — confident wrong answer** |
| A14 | `drug ""` (empty) | reject the query | **matches all 5,116 drugs, "reporting the first": a full profile of levobupivacaine**, an arbitrary database-order record | **FAIL — confident wrong answer** |
| A15 | `disease "%"` (SQL LIKE wildcard) | reject or treat literally | identical to A12 — the query is interpolated into a `LIKE` pattern unescaped, so `%` matches everything | **FAIL — confident wrong answer** |
| A16 | `drug "%"` (SQL LIKE wildcard) | reject or treat literally | identical to A14 (levobupivacaine profile) | **FAIL — confident wrong answer** |
| A17 | `disease "cancer"` (very broad) | a broad question should not silently become a narrow one | 85 conditions match; the tool reports **Non-small cell lung cancer** (largest), with the match count disclosed but the narrowing chosen by size alone | FINDING |
| A18 | `disease "infection"` (very broad) | same | 239 conditions match; reports **Infection of skin AND/OR subcutaneous tissue** | FINDING |
| A19 | `disease "grippe"` (German) | no English match expected | clean refusal | PASS |
| A20 | `disease "diabète"` (French) | no English match expected | clean refusal | PASS |
| A21 | `drug "paracetamol"` (non-US name) | resolve | profile for paracetamol; `drug "acetaminophen"` also resolves to the same record via synonyms | PASS |

**Pattern in the failures.** A12–A16 are one bug wearing five costumes:
the query string is placed inside a SQL `LIKE '%…%'` pattern with no
emptiness check and no escaping of LIKE wildcards. An empty query is
therefore not an error but a match-everything pattern, and the tool's
"report the largest / report the first" fallback converts it into a
full, authoritative-looking report about something the user never
asked. A7 is a data-coverage gap (DrugCentral's synonym list), not a
code fault — but it reaches the user identically, as a dead end on the
best-known brand name in the file, while lesser-known brands (A8, A9)
work.

---

## 3. Internal consistency — printed profile vs the source files

Fields compared against the raw source files in `data/` and
`data/raw/` (structures.tsv, synonyms.tsv, struct2atc.tsv,
drugcentral_FDA_Approved.csv, drugcentral_targets.tsv.gz,
omop_relationship.tsv, faers.tsv) — i.e., against what the build was
supposed to ingest, field by field.

### 3.1 Metformin (struct 1725) — field by field: PASS, 10/10

| Field | Tool prints | Source file | Match |
|---|---|---|---|
| Name | metformin | metformin | ✓ |
| Formula | C4H11N5 | C4H11N5 | ✓ |
| Molecular weight | 129.167 | 129.167 | ✓ |
| CAS | 657-24-9 | 657-24-9 | ✓ |
| InChIKey | XZWYZXLIPXDOLR-UHFFFAOYSA-N | identical | ✓ |
| FDA-approved flag | yes | present in FDA_Approved.csv | ✓ |
| ATC codes | 23 codes (A10BA02 + 22 A10BD…) | 23 codes | ✓ |
| Synonyms shown | 6 (LA 6023, LA-6023, N,N-dimethylguanylguanidine, glucophage, metformin HCl, metformin hydrochloride) | 7 rows incl. the name itself → 6 others | ✓ |
| Human targets | 6 accessions, with MOA flag, actions, and best activity per accession (complex I: MOA + INHIBITOR, no value; DPP4 IC50 4.54; SLC22A1 IC50 2.697; SLC22A2 IC50 3.401; SLC22A3 Km 2.499; PRKAB1 no value) | 6 human accessions; every MOA flag, action set, and best (value, type) pair identical | ✓ |
| Indications / off-label / contraindications | 4 / 5 / 58 conditions, alphabetical | 4 / 5 / 58 distinct conditions, identical sets | ✓ |
| FAERS top 15 | Lactic acidosis (LLR 44808.8, thr 9.4, 18,642 reports) … Hyperlactacidaemia (1454.9) | identical order, LLR, threshold, and report counts for all 15 | ✓ |

### 3.2 Thalidomide (struct 2616) — spot fields: PASS, with one note

Targets 4 = 4 raw human accessions ✓ · indications 3 = 3 ✓ ·
contraindications 10 = 10 ✓ · ATC L04AX02 ✓ · formula C13H10N2O4,
MW 258.233, CAS 50-35-1, InChIKey — all identical ✓.
**Note:** off-label uses — the source file carries 11 rows but only 9
distinct condition names (one condition, "Refractory upper
gastrointestinal bleeding due to angiodysplasia," appears three times).
The built database stores the duplicate rows; the profile dedupes on
display (prints 9). No scoring path is affected (all use DISTINCT
struct_id), but the database is not as clean as the display suggests.
**Grade: FINDING (minor, data hygiene).**

### 3.3 Propranolol (struct 2303) — spot fields: PASS

Targets 21 = 21 ✓ · indications 17 = 17 ✓ · contraindications 40 = 40 ✓ ·
off-label 5 = 5 ✓ · ATC C07AA05, C07BA05, C07FX01 ✓ · formula
C16H21NO2, MW 259.349, CAS 525-66-6, InChIKey — all identical ✓.

### 3.4 Cross-cutting observation: "targets" that are whole complexes

**FINDING (presentational, inherited from the source data).**
DrugCentral stores some multi-protein complexes as a single row whose
accession and gene fields are pipe-joined lists. The tool ingests and
displays them as single "targets": metformin's mechanism target prints
as a 51-gene string (the entire NADH dehydrogenase complex I), and
labelled-drug target lists in disease reports show entries like
`CHRNB2|CHRNA3` and a 7-gene NMDA-receptor string for amantadine.
Target *counts* therefore mix single proteins and whole complexes, and
the signature arithmetic treats a 51-protein complex as one target
with weight equal to a single protein's. Faithful to the source;
misleading to read.

**Section 3 verdict: PASS.** The build is faithful — no field was found
that the tool misprints, drops, or invents. The two findings are
inherited data properties (duplicate rows; complex-as-target), surfaced
here because the tool passes them through without remark.

---

## 4. Limits probes

### 4.1 Tiny end — "Hemangioma" (1 labelled drug): FINDING

Input: `disease "hemangioma"`. No crash; the report is formally
complete. But with one labelled drug, the "target signature" is simply
propranolol's entire recorded binding profile — including its
metabolic enzymes (CYP2D6, CYP1A2) and transporter (ABCB1) — every
target weighted 1. Consequences visible in the output:

- Top candidates are **propafenone (score 15, "71% of signature")** and
  **chlorpromazine (62%)** — artefacts of propranolol's promiscuous
  binding, while the targets that actually mediate the anti-haemangioma
  effect (ADRB1, ADRB2) sit unweighted in the middle of the list.
- "Related conditions" degenerates: every other propranolol indication
  "shares 21 signature targets," a five-way tie carrying no information.
- The signature display itself is silently truncated: 21 targets exist,
  15 are printed, with no "+6 more" note (the candidate list likewise
  prints 15 without saying it is a top-15).

At n = 1 the percentages look authoritative and mean almost nothing.
The tool does not warn that the condition rests on a single drug.

### 4.2 Huge end — "Hypertensive disorder" (112 labelled drugs): FINDING

(The same report the empty query produces in A12.) No crash; the
signature's top is pharmacologically sane (ADRB2 and ACE hit by 19
labelled drugs each, ADRB1 18, CACNA1C 13). The candidate list is not:

- **#1 candidate is clotrimazole** (score 236, 37% of signature) — a
  topical antifungal — followed by chlorpromazine, **astemizole**,
  clozapine, risperidone, haloperidol, fluphenazine, tamoxifen,
  quetiapine, thioridazine… a parade of promiscuous aminergic binders.
  The mechanism is visible in the reasons the tool itself prints: the
  112 labelled drugs' collective side-profiles load the signature with
  HTR1A/HTR2A/KCNH2/ABCB1 weight, and any drug with a large weak-binding
  panel harvests it. This is the README's documented "promiscuity bias"
  at maximum amplitude — confirmed, and worse at scale than at the
  rheumatoid-arthritis size used in verification.
- **Astemizole is presented under the banner "FDA-approved drugs NOT
  labelled for this condition."** Astemizole was withdrawn from the US
  market in 1999 over cardiac toxicity. It sits in DrugCentral's FDA
  approval list as a historically approved substance, and the tool
  repeats the label without distinction. A candidate list that cannot
  tell a withdrawn drug from a marketed one is a real-world hazard in
  an otherwise honest report.

**Section 4 verdict:** the tool is stable at both edges — nothing
crashes, everything is explainable from the printed reasons — but
ranking *quality* degrades at both ends: meaningless precision at
n = 1, promiscuity capture at n = 112.

---

## 5. The tool's real weaknesses, in priority order

1. **Empty / whitespace / `%` queries return confident wrong answers.**
   No emptiness check, no LIKE-wildcard escaping: the query matches
   everything and the largest/first fallback prints a full report on
   Hypertensive disorder or levobupivacaine. The most dangerous failure
   found, because it wears the tool's full authority. (§2 A12–A16)
2. **Scores do not separate signal from noise, and promiscuity wins at
   scale.** A negative control (omeprazole, score 5, rank 90) beats a
   true positive (thalidomide, score 5, rank 114); an antifungal tops
   the hypertension candidates. There is no normalisation by a drug's
   total target count — the fix the README itself anticipates. (§1.7,
   §4.2)
3. **"Largest match wins" silently answers a different question.**
   "Alopecia" reports on alopecia areata and hides the minoxidil
   record; "cancer" becomes non-small-cell lung cancer; "infection"
   becomes skin infection. The disclosure line exists, but the user's
   condition is replaced, not clarified. (§1.1, §2 A17–A18)
4. **Single-drug conditions degenerate without warning.** The signature
   is one drug's off-target profile; percentages (71%) imply strength
   the data cannot support; and a sole-known-drug success (propranolol)
   is unvalidatable by the method in principle. (§1.5, §4.1)
5. **The "FDA-approved" pool includes withdrawn drugs.** Astemizole
   (withdrawn 1999) is offered as a candidate under that banner.
   Approval history needs a marketed/withdrawn distinction the current
   data path does not carry. (§4.2)
6. **Name coverage gaps pass straight through.** "Viagra" is not found
   — DrugCentral's synonym list lacks it — while Propecia and Rogaine
   resolve. Combined with no fuzzy matching (misspellings A4–A6 fail
   safely but finally), lookup success depends entirely on which names
   the source happened to record. (§2 A7)
7. **Inherited data quirks are displayed without remark:** whole
   protein complexes counted and printed as single pipe-joined
   "targets"; duplicate indication rows stored in the database;
   signature lists silently truncated at 15. (§3.2, §3.4, §4.1)

## What held up

Worth recording with the same plainness: the build is **faithful** —
§3 found no misprinted, dropped, or invented field across three drugs
and ten field groups. The refusal behaviour for nonexistent and
non-English inputs is honest throughout. And the machinery, when a
condition has several mechanistically coherent labelled drugs, can be
genuinely good: gabapentin ranked **1st of 181** and bupropion **4th–5th**
in leave-one-out — the tool would have found two of the most famous
repurposings of the last thirty years, on the first page, with its
reasons printed beside them.

*End of report. Test and report only — no fixes were made in this run.*
