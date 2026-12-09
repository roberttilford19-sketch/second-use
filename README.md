# Second Use — a drug-repurposing scout

> **The idea:** Wes Cecil, from his lecture *"The Ethics of Artificial
> Intelligence"* (2022) — take the drugs humanity has already tested and
> approved, compare their recorded properties, and search them for cures
> to diseases nobody has treated. The drugs are already human-tested;
> what has been missing is the search.
>
> **The implementation:** built at the desk of Robert Tilford, Hays,
> Kansas, December 2026. **The data:** DrugCentral (University of New
> Mexico), CC BY-SA 4.0. **The licence:** CC BY-SA 4.0 — free, given away.

## ⚠ Research tool — not medical advice

Everything this program prints is drawn from public records. Candidate
matches are **computational suggestions for qualified scientific and
clinical review only — never treatment recommendations.** Whether a
candidate drug actually treats a disease is settled in laboratories and
clinical trials, not by this software. Do not use any drug for any
condition on the basis of this tool's output.

## What it does

**Disease-first.** Give it a condition, and it returns:

- the drugs whose FDA labels (via DrugCentral) cover that condition,
  with their recorded targets;
- the condition's *target signature* — the targets of those labelled
  drugs, weighted by how many labelled drugs hit each one;
- *related conditions* (shared labelled drugs, shared signature targets);
- a ranked list of **candidate drugs**: FDA-approved drugs *not*
  labelled for the condition whose recorded targets overlap the
  signature — every rank with its score and its shared targets shown as
  the reason.

**Drug-first.** Give it a drug, and it returns the drug's full recorded
profile — identity, approval status, ATC codes, synonyms, recorded
targets with mechanism-of-action flags and action types, labelled
indications, recorded off-label uses, contraindications, and its
strongest FDA FAERS adverse-event signals — followed by **candidate
other indications** ranked by the same target-overlap method, each
labelled a computational suggestion requiring clinical validation.

Reports print to the terminal and, with `--html FILE`, also write a
single static HTML page with the same content.

## Quick start

Requires only Python 3 (standard library — no packages to install) and
works fully offline once the data is fetched and built.

```sh
python3 tool/fetch_drugcentral.py data/raw   # one-time data download (free, no key)
# plus two bulk files from the DrugCentral download page:
curl -L "https://unmtid-dbs.net/download/DrugCentral/2027/drug.target.interaction.tsv.gz" \
     -o data/drugcentral_targets.tsv.gz
curl -L "https://drugcentral.org/static/FDA_Approved.csv" \
     -o data/drugcentral_FDA_Approved.csv
python3 tool/second_use.py build             # build the local database
python3 tool/second_use.py disease "rheumatoid arthritis"
python3 tool/second_use.py drug "sildenafil" --html sildenafil.html
```

The database built on 2026-12-08 (DrugCentral dbversion 56) holds 5,116
drug substances, 22,364 curated target interactions, 42,511
drug–condition relationships, and 473,349 adverse-event signal rows.
See `verification/VERIFICATION.md` for the two end-to-end verification
queries and their full captured outputs.

## How the ranking works (and what it is worth)

A condition's signature weights each target by the number of labelled
drugs that hit it. A candidate's raw overlap is the sum of those weights
over the targets it shares with the signature, and its ranking score is
that overlap **normalised by the candidate's total recorded target
count**, so a drug is not rewarded merely for having been screened
against a large panel of targets. Both numbers are printed for every
candidate. This is a deliberately simple, fully explainable heuristic:
every number in the output can be traced to named drugs, named targets,
and named records. It is one real method among several in the
repurposing literature (others use gene-expression signatures,
molecular docking, and knowledge graphs — all needing data or machinery
this free v1 does not carry).

## Limitations — read before believing any output

1. **Promiscuity bias (partly corrected).** Candidate ranking now
   divides the raw overlap by the drug's total recorded target count,
   so panel size alone cannot win (in the first version a topical
   antifungal topped the hypertension candidates on panel breadth
   alone). Normalisation is a blunt correction, not a cure: it also
   discounts genuinely broad drugs, so the report prints the raw
   overlap beside the normalised score, and names the largest absolute
   overlaps that fall outside the ranking. Judge the shared targets,
   not just either score.
2. **FAERS signals are confounded.** Spontaneous reports reflect the
   diseases of the people taking a drug as well as the drug's effects.
   A signal is a statistical association, not a proven side effect.
3. **Labels are the record.** Indications come from FDA labels via
   DrugCentral's mapping; wording and coverage vary. Absence in the
   data is not absence in the world.
4. **Binding is not efficacy.** The target file includes weak and
   in-vitro-only interactions. A shared target is a reason to look,
   never a reason to conclude.
5. **Nothing here validates a candidate.** Validation is laboratory
   and clinical work. This tool's whole job is to make the *search*
   cheap, honest, and inspectable.

## Files

- `tool/fetch_drugcentral.py` — downloads the data (free API, no key).
- `tool/second_use.py` — the tool: `build`, `drug`, `disease`.
- `data/` — downloaded source files and the built `second_use.db`.
- `notes/DATA_SOURCES.md` — every source checked, its licence, and why
  it was used or dropped (RepoDB and DrugBank were dropped; ChEMBL,
  Open Targets, and PubChem verified but not needed).
- `verification/` — the verification record and captured outputs.
- `LICENSE.txt` — CC BY-SA 4.0, matching the data licence.

## Credit

Idea: **Wes Cecil**, *"The Ethics of Artificial Intelligence"* (2022).
Implementation: **Robert Tilford's desk**, Hays, Kansas.
Data: **DrugCentral**, University of New Mexico (CC BY-SA 4.0).

Built to be given away. If it is useful, pass it on — and keep it free.
