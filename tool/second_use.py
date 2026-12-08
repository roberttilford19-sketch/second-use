#!/usr/bin/env python3
"""Second Use — a drug-repurposing scout built on open data.

The idea: Wes Cecil, from his lecture "The Ethics of Artificial Intelligence"
(2022) — search the drugs humanity has already tested and approved, comparing
their recorded properties, to find candidates for diseases nobody treats.

The implementation: built at the desk of Robert Tilford, Hays, Kansas,
December 2026. Free software, given away.

Data: DrugCentral (University of New Mexico), CC BY-SA 4.0 — drugs, targets
and mechanisms, labelled indications, and FDA FAERS adverse-event signals.
See notes/DATA_SOURCES.md for the full provenance and licence record.

WHAT THIS TOOL DOES
  Given a disease, it lists the drugs labelled for it, then ranks other
  approved drugs by how strongly their recorded targets overlap the target
  "signature" of the drugs already used for that disease — with the shared
  targets shown as the reason for every rank.
  Given a drug, it prints the drug's recorded profile (targets, labelled
  indications, off-label uses, contraindications, adverse-event signals)
  and ranks other conditions the same overlap method suggests.

WHAT THIS TOOL DOES NOT DO
  It does not recommend treatments. Every candidate it prints is a
  computational suggestion — a hypothesis for qualified scientific and
  clinical review. Whether any candidate actually treats any disease is
  settled in laboratories and trials, not by this program.

Usage:
  python3 second_use.py build                 # build the local database
  python3 second_use.py drug NAME             # drug-first report
  python3 second_use.py disease NAME          # disease-first report
  add --html FILE to either report to also write a static HTML page.
"""
import argparse
import csv
import gzip
import html
import os
import sqlite3
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "data", "raw")
DB_PATH = os.path.join(ROOT, "data", "second_use.db")
TARGETS_GZ = os.path.join(ROOT, "data", "drugcentral_targets.tsv.gz")
FDA_CSV = os.path.join(ROOT, "data", "drugcentral_FDA_Approved.csv")

HEADER = """================================================================================
SECOND USE — a drug-repurposing scout
Idea: Wes Cecil, from his lecture "The Ethics of Artificial Intelligence" —
searching the drugs already tested and approved for uses nobody has tried.
Implementation: built at the desk of Robert Tilford, Hays, Kansas (Dec 2026).
Data: DrugCentral (Univ. of New Mexico), CC BY-SA 4.0. Free software.
--------------------------------------------------------------------------------
RESEARCH TOOL — NOT MEDICAL ADVICE. Everything below is drawn from public
records. Candidate matches are computational suggestions for qualified
scientific and clinical review only — never treatment recommendations.
================================================================================
"""

DISCLAIMER_SHORT = (
    "Research candidates for qualified review only — not medical advice, "
    "not a treatment recommendation."
)


# ---------------------------------------------------------------- build ----
def _read_tsv(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        yield from csv.DictReader(fh, delimiter="\t", quotechar='"')


def build():
    need = ["structures.tsv", "synonyms.tsv", "omop_relationship.tsv", "faers.tsv", "struct2atc.tsv"]
    missing = [n for n in need if not os.path.exists(os.path.join(RAW, n))]
    if missing:
        sys.exit(f"Missing raw files {missing}. Run fetch_drugcentral.py first.")
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    db = sqlite3.connect(DB_PATH)
    c = db.cursor()
    c.executescript(
        """
        CREATE TABLE drugs (struct_id INTEGER PRIMARY KEY, name TEXT, formula TEXT,
                            molweight REAL, smiles TEXT, inchikey TEXT, cas TEXT);
        CREATE TABLE synonyms (struct_id INTEGER, name TEXT);
        CREATE TABLE approved (struct_id INTEGER PRIMARY KEY);
        CREATE TABLE targets (struct_id INTEGER, accession TEXT, gene TEXT,
                              target_name TEXT, target_class TEXT, action_type TEXT,
                              moa INTEGER, act_value REAL, act_type TEXT, human INTEGER);
        CREATE TABLE indications (struct_id INTEGER, condition TEXT, condition_key TEXT,
                                  relationship TEXT);
        CREATE TABLE adverse (struct_id INTEGER, event TEXT, llr REAL, threshold REAL,
                              reports INTEGER);
        CREATE TABLE atc (struct_id INTEGER, code TEXT);
        """
    )
    n = 0
    for r in _read_tsv(os.path.join(RAW, "structures.tsv")):
        try:
            sid = int(r["id"])
        except (TypeError, ValueError):
            continue
        c.execute(
            "INSERT OR REPLACE INTO drugs VALUES (?,?,?,?,?,?,?)",
            (sid, r.get("name", ""), r.get("cd_formula", ""), _f(r.get("cd_molweight")),
             r.get("smiles", ""), r.get("inchikey", ""), r.get("cas_reg_no", "")),
        )
        n += 1
    print(f"drugs: {n}")

    n = 0
    for r in _read_tsv(os.path.join(RAW, "synonyms.tsv")):
        try:
            sid = int(r["id"])
        except (TypeError, ValueError):
            continue
        if r.get("name"):
            c.execute("INSERT INTO synonyms VALUES (?,?)", (sid, r["name"]))
            n += 1
    print(f"synonyms: {n}")

    n = 0
    with open(FDA_CSV, newline="", encoding="utf-8", errors="replace") as fh:
        for row in csv.reader(fh):
            if row and row[0].strip().isdigit():
                c.execute("INSERT OR IGNORE INTO approved VALUES (?)", (int(row[0]),))
                n += 1
    print(f"fda-approved struct ids: {n}")

    n = 0
    with gzip.open(TARGETS_GZ, "rt", encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh, delimiter="\t", quotechar='"'):
            try:
                sid = int(r["STRUCT_ID"])
            except (TypeError, ValueError):
                continue
            c.execute(
                "INSERT INTO targets VALUES (?,?,?,?,?,?,?,?,?,?)",
                (sid, r.get("ACCESSION", ""), r.get("GENE", ""), r.get("TARGET_NAME", ""),
                 r.get("TARGET_CLASS", ""), r.get("ACTION_TYPE", ""),
                 1 if (r.get("MOA") or "").strip() else 0, _f(r.get("ACT_VALUE")),
                 r.get("ACT_TYPE", ""), 1 if r.get("ORGANISM") == "Homo sapiens" else 0),
            )
            n += 1
    print(f"target interactions: {n}")

    n = 0
    for r in _read_tsv(os.path.join(RAW, "omop_relationship.tsv")):
        rel = (r.get("relationship_name") or "").strip().lower()
        cond = (r.get("concept_name") or "").strip()
        if rel not in ("indication", "contraindication", "off-label use") or not cond:
            continue
        try:
            sid = int(r["struct_id"])
        except (TypeError, ValueError):
            continue
        c.execute("INSERT INTO indications VALUES (?,?,?,?)", (sid, cond, cond.lower(), rel))
        n += 1
    print(f"indication rows: {n}")

    n = 0
    for r in _read_tsv(os.path.join(RAW, "faers.tsv")):
        if (r.get("level") or "").strip() != "PT":
            continue
        try:
            sid = int(r["struct_id"])
        except (TypeError, ValueError):
            continue
        c.execute(
            "INSERT INTO adverse VALUES (?,?,?,?,?)",
            (sid, (r.get("meddra_name") or "").strip(), _f(r.get("llr")),
             _f(r.get("llr_threshold")), _i(r.get("drug_ae"))),
        )
        n += 1
    print(f"adverse-event rows (PT level): {n}")

    n = 0
    for r in _read_tsv(os.path.join(RAW, "struct2atc.tsv")):
        try:
            sid = int(r["struct_id"])
        except (TypeError, ValueError):
            continue
        if r.get("atc_code"):
            c.execute("INSERT INTO atc VALUES (?,?)", (sid, r["atc_code"]))
            n += 1
    print(f"atc rows: {n}")

    for t, col in [("synonyms", "name"), ("targets", "struct_id"), ("targets", "accession"),
                   ("indications", "condition_key"), ("indications", "struct_id"),
                   ("adverse", "struct_id")]:
        c.execute(f"CREATE INDEX idx_{t}_{col} ON {t}({col})")
    db.commit()
    db.close()
    print(f"Built {DB_PATH}")


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _i(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------- lookup ----
def open_db():
    if not os.path.exists(DB_PATH):
        sys.exit("Database not built yet. Run: python3 second_use.py build")
    return sqlite3.connect(DB_PATH)


def find_drug(db, name):
    q = name.strip().lower()
    rows = db.execute(
        "SELECT struct_id, name FROM drugs WHERE lower(name) = ?", (q,)
    ).fetchall()
    if not rows:
        rows = db.execute(
            "SELECT DISTINCT d.struct_id, d.name FROM drugs d "
            "JOIN synonyms s ON s.struct_id = d.struct_id WHERE lower(s.name) = ?",
            (q,),
        ).fetchall()
    if not rows:
        rows = db.execute(
            "SELECT DISTINCT d.struct_id, d.name FROM drugs d "
            "LEFT JOIN synonyms s ON s.struct_id = d.struct_id "
            "WHERE lower(d.name) LIKE ? OR lower(s.name) LIKE ?",
            (f"%{q}%", f"%{q}%"),
        ).fetchall()
    return rows


def drug_targets(db, sid):
    """Human target rows for a drug: accession -> dict."""
    out = {}
    for acc, gene, tname, tclass, action, moa, val, atype in db.execute(
        "SELECT accession, gene, target_name, target_class, action_type, moa, "
        "act_value, act_type FROM targets WHERE struct_id = ? AND human = 1 AND accession != ''",
        (sid,),
    ):
        cur = out.setdefault(acc, {"gene": gene, "name": tname, "class": tclass,
                                   "actions": set(), "moa": False, "best": None})
        if action:
            cur["actions"].add(action)
        if moa:
            cur["moa"] = True
        if val is not None and (cur["best"] is None or val > cur["best"][0]):
            cur["best"] = (val, atype)
    return out


def condition_drugs(db, cond_key):
    return db.execute(
        "SELECT DISTINCT struct_id FROM indications WHERE condition_key = ? AND relationship = 'indication'",
        (cond_key,),
    ).fetchall()


def signature(db, cond_key):
    """Target signature of a condition: accession -> number of indicated drugs hitting it."""
    sig = defaultdict(int)
    for (sid,) in condition_drugs(db, cond_key):
        for acc in drug_targets(db, sid):
            sig[acc] += 1
    return sig


def gene_of(db, acc):
    row = db.execute("SELECT gene, target_name FROM targets WHERE accession = ? LIMIT 1", (acc,)).fetchone()
    return row if row else ("", acc)


# -------------------------------------------------------------- reports ----
def drug_report(db, sid, name):
    L = [HEADER]
    d = db.execute("SELECT name, formula, molweight, smiles, inchikey, cas FROM drugs WHERE struct_id = ?", (sid,)).fetchone()
    approved = db.execute("SELECT 1 FROM approved WHERE struct_id = ?", (sid,)).fetchone() is not None
    L.append(f"DRUG PROFILE — {d[0]}")
    L.append(f"  Formula: {d[1]}   Molecular weight: {d[2]}   CAS: {d[5]}")
    L.append(f"  InChIKey: {d[4]}")
    L.append(f"  FDA-approved substance (DrugCentral approval list): {'yes' if approved else 'not listed'}")
    atcs = [r[0] for r in db.execute("SELECT DISTINCT code FROM atc WHERE struct_id = ?", (sid,))]
    if atcs:
        L.append(f"  ATC codes: {', '.join(sorted(atcs))}")
    syns = [r[0] for r in db.execute("SELECT DISTINCT name FROM synonyms WHERE struct_id = ? AND lower(name) != lower(?) LIMIT 12", (sid, d[0]))]
    if syns:
        L.append(f"  Also recorded as: {', '.join(syns)}")
    L.append("")

    tg = drug_targets(db, sid)
    L.append(f"RECORDED TARGETS (human, {len(tg)}):")
    if not tg:
        L.append("  None recorded in DrugCentral's curated interaction file.")
    for acc, t in sorted(tg.items(), key=lambda kv: (not kv[1]["moa"], kv[1]["gene"])):
        bits = [t["gene"] or t["name"]]
        if t["moa"]:
            bits.append("mechanism-of-action target")
        if t["actions"]:
            bits.append("action: " + ", ".join(sorted(t["actions"])))
        if t["best"]:
            bits.append(f"strongest recorded activity ({t['best'][1]} value {t['best'][0]}, -log scale as recorded)")
        L.append(f"  - {' · '.join(bits)}")
    L.append("")

    for rel, title in [("indication", "LABELLED INDICATIONS"),
                       ("off-label use", "RECORDED OFF-LABEL USES"),
                       ("contraindication", "CONTRAINDICATIONS")]:
        conds = [r[0] for r in db.execute(
            "SELECT DISTINCT condition FROM indications WHERE struct_id = ? AND relationship = ? ORDER BY condition",
            (sid, rel))]
        L.append(f"{title} ({len(conds)}):")
        L.extend(f"  - {x}" for x in conds) if conds else L.append("  None recorded.")
        L.append("")

    aes = db.execute(
        "SELECT event, llr, threshold, reports FROM adverse WHERE struct_id = ? "
        "ORDER BY llr DESC LIMIT 15", (sid,)).fetchall()
    L.append("STRONGEST ADVERSE-EVENT SIGNALS (FDA FAERS, post-marketing reports):")
    L.append("  Ranked by log-likelihood ratio (LLR); a signal above its threshold is a")
    L.append("  statistical association in spontaneous reports, not a proven side effect.")
    if not aes:
        L.append("  None recorded.")
    for ev, llr, thr, rep in aes:
        L.append(f"  - {ev} (LLR {llr:.1f} vs threshold {thr:.1f}; {rep} reports with this drug)")
    L.append("")

    # Candidate other indications by target overlap
    own_conds = {r[0] for r in db.execute(
        "SELECT DISTINCT condition_key FROM indications WHERE struct_id = ? AND relationship IN ('indication','off-label use')",
        (sid,))}
    scored = []
    if tg:
        all_conds = db.execute(
            "SELECT condition_key, MAX(condition) FROM indications WHERE relationship = 'indication' "
            "GROUP BY condition_key").fetchall()
        for ckey, cname in all_conds:
            if ckey in own_conds:
                continue
            sig = signature(db, ckey)
            overlap = {a: sig[a] for a in tg if a in sig}
            if len(overlap) >= 2:
                scored.append((sum(overlap.values()), len(overlap), cname, overlap))
        scored.sort(reverse=True)
    L.append("CANDIDATE OTHER INDICATIONS — COMPUTATIONAL SUGGESTIONS ONLY:")
    L.append("  Conditions whose labelled drugs share at least two of this drug's targets.")
    L.append("  Score = how many of those conditions' labelled drugs hit the shared targets.")
    if not scored:
        L.append("  None meet the two-shared-target bar.")
    for score, k, cname, overlap in scored[:10]:
        genes = ", ".join(sorted({gene_of(db, a)[0] or a for a in overlap}))
        L.append(f"  - {cname} (score {score}; shared targets: {genes})")
    L.append("")
    L.append(DISCLAIMER_SHORT)
    return "\n".join(L) + "\n"


def disease_report(db, query):
    L = [HEADER]
    q = query.strip().lower()
    matches = db.execute(
        "SELECT condition_key, MAX(condition), COUNT(DISTINCT struct_id) FROM indications "
        "WHERE relationship = 'indication' AND condition_key LIKE ? GROUP BY condition_key "
        "ORDER BY COUNT(DISTINCT struct_id) DESC", (f"%{q}%",)).fetchall()
    if not matches:
        L.append(f"No labelled indications found matching '{query}'.")
        L.append("Try a shorter or different form of the condition name.")
        L.append("")
        L.append(DISCLAIMER_SHORT)
        return "\n".join(L) + "\n"
    if len(matches) > 1:
        L.append(f"'{query}' matches {len(matches)} recorded conditions; reporting the one with")
        L.append("the most labelled drugs. Others: " + ", ".join(m[1] for m in matches[1:6]) + ".")
        L.append("")
    ckey, cname, _ = matches[0]
    L.append(f"CONDITION — {cname}")
    L.append("")

    known = condition_drugs(db, ckey)
    L.append(f"DRUGS LABELLED FOR THIS CONDITION ({len(known)}):")
    known_ids = set()
    for (sid,) in known:
        known_ids.add(sid)
        nm = db.execute("SELECT name FROM drugs WHERE struct_id = ?", (sid,)).fetchone()
        tg = drug_targets(db, sid)
        genes = ", ".join(sorted({t["gene"] for t in tg.values() if t["gene"]})) or "no targets recorded"
        L.append(f"  - {nm[0] if nm else sid} — targets: {genes}")
    L.append("")

    sig = signature(db, ckey)
    L.append(f"TARGET SIGNATURE (targets of the labelled drugs, by how many labelled drugs hit them):")
    for acc, cnt in sorted(sig.items(), key=lambda kv: -kv[1])[:15]:
        g, tn = gene_of(db, acc)
        L.append(f"  - {g or tn} (hit by {cnt} labelled drug{'s' if cnt != 1 else ''})")
    L.append("")

    # Related conditions: share labelled drugs or signature targets
    rel = []
    my_drugs = known_ids
    for ck2, cn2 in db.execute(
        "SELECT condition_key, MAX(condition) FROM indications WHERE relationship='indication' "
        "AND condition_key != ? GROUP BY condition_key", (ckey,)):
        other = {r[0] for r in condition_drugs(db, ck2)}
        shared_drugs = len(my_drugs & other)
        sig2 = signature(db, ck2)
        shared_targets = len(set(sig) & set(sig2))
        if shared_drugs or shared_targets >= 3:
            rel.append((shared_drugs, shared_targets, cn2))
    rel.sort(reverse=True)
    L.append("RELATED CONDITIONS (shared labelled drugs / shared signature targets):")
    if not rel:
        L.append("  None found.")
    for sd, st, cn2 in rel[:5]:
        L.append(f"  - {cn2} (shares {sd} labelled drugs, {st} signature targets)")
    L.append("")

    # Candidate drugs: FDA-approved, not labelled for this condition, target overlap
    total_w = sum(sig.values()) or 1
    cands = []
    for (sid,) in db.execute("SELECT struct_id FROM approved"):
        if sid in known_ids:
            continue
        tg = drug_targets(db, sid)
        overlap = {a: sig[a] for a in tg if a in sig}
        if overlap:
            cands.append((sum(overlap.values()), len(overlap), sid, overlap))
    cands.sort(key=lambda x: (-x[0], -x[1]))
    L.append("CANDIDATE DRUGS — COMPUTATIONAL SUGGESTIONS ONLY:")
    L.append("  FDA-approved drugs NOT labelled for this condition whose recorded targets")
    L.append("  overlap the signature above. Score = sum, over shared targets, of how many")
    L.append("  labelled drugs hit each target; % = share of the whole signature weight.")
    if not cands:
        L.append("  None found.")
    for score, k, sid, overlap in cands[:15]:
        nm = db.execute("SELECT name FROM drugs WHERE struct_id = ?", (sid,)).fetchone()
        parts = []
        ranked = sorted(overlap, key=lambda a: -overlap[a])
        for a in ranked[:8]:
            g, tn = gene_of(db, a)
            parts.append(f"{g or tn} (hit by {overlap[a]} labelled)")
        if len(ranked) > 8:
            parts.append(f"+{len(ranked) - 8} more shared targets")
        L.append(f"  - {nm[0] if nm else sid} — score {score} ({100.0*score/total_w:.0f}% of signature); shared: {'; '.join(parts)}")
    L.append("")
    L.append(DISCLAIMER_SHORT)
    return "\n".join(L) + "\n"


def to_html(text, title):
    body = html.escape(text)
    return (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        f"<title>{html.escape(title)}</title>"
        "<style>body{font-family:Georgia,serif;max-width:60em;margin:2em auto;padding:0 1em;"
        "background:#fdfcf8;color:#1a1a1a}pre{white-space:pre-wrap;font-family:ui-monospace,Menlo,Consolas,monospace;"
        "font-size:.86em;line-height:1.45}</style></head><body><pre>"
        + body + "</pre></body></html>\n"
    )


def main():
    ap = argparse.ArgumentParser(prog="second_use", description="Second Use — a drug-repurposing scout (research tool, not medical advice).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    for name in ("drug", "disease"):
        p = sub.add_parser(name)
        p.add_argument("query")
        p.add_argument("--html", metavar="FILE")
    args = ap.parse_args()

    if args.cmd == "build":
        build()
        return
    db = open_db()
    if args.cmd == "drug":
        rows = find_drug(db, args.query)
        if not rows:
            sys.exit(f"No drug found matching '{args.query}'.")
        if len(rows) > 1:
            print(f"'{args.query}' matches {len(rows)} drugs; reporting the first. All matches:")
            for sid, nm in rows[:10]:
                print(f"  - {nm} (id {sid})")
            print()
        sid, nm = rows[0]
        text = drug_report(db, sid, nm)
        title = f"Second Use — drug profile: {nm}"
    else:
        text = disease_report(db, args.query)
        title = f"Second Use — condition report: {args.query}"
    print(text)
    if getattr(args, "html", None):
        with open(args.html, "w", encoding="utf-8") as fh:
            fh.write(to_html(text, title))
        print(f"[HTML report written to {args.html}]")


if __name__ == "__main__":
    main()
