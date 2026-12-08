#!/usr/bin/env python3
"""Fetch the DrugCentral tables this tool needs, via the public DrugCentral API.

Data source: DrugCentral (https://drugcentral.org), University of New Mexico.
Licence: Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0) —
see https://creativecommons.org/licenses/by-sa/4.0/legalcode and the
"License" link at https://drugcentral.org/privacy .

No API key, account, or payment is required. This script downloads:
  structures.tsv        - one row per drug substance (names, SMILES, InChIKey)
  synonyms.tsv          - drug name synonyms
  omop_relationship.tsv - drug <-> condition relationships (indication,
                          contraindication, off-label use) from drug labels
  faers.tsv             - drug <-> adverse-event pairs from FDA FAERS with
                          log-likelihood-ratio (LLR) statistics
  struct2atc.tsv        - drug -> ATC code assignments (therapeutic classes)

Usage: python3 fetch_drugcentral.py [output_dir]
"""
import json
import os
import sys
import time
import urllib.request

API = "https://api.drugcentral.org"
PAGE = 5000


def fetch(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "second-use/0.1 (open research tool)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"failed to fetch {url}: {last}")


def fetch_tsv(endpoint, out_path):
    """Paginate a /tsv export endpoint; write one file with a single header."""
    rows = 0
    skip = 0
    header = None
    with open(out_path, "w", encoding="utf-8") as fh:
        while True:
            raw = fetch(f"{API}{endpoint}?skip={skip}&limit={PAGE}").decode("utf-8", "replace")
            lines = raw.splitlines()
            if not lines:
                break
            if header is None:
                header = lines[0]
                fh.write(header + "\n")
            body = lines[1:]
            if not body:
                break
            for ln in body:
                fh.write(ln + "\n")
            rows += len(body)
            if len(body) < PAGE:
                break
            skip += PAGE
    return rows


def fetch_json_tsv(endpoint, out_path, columns):
    """Paginate a JSON list endpoint; write as TSV with the given columns."""
    rows = 0
    skip = 0
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\t".join(columns) + "\n")
        while True:
            raw = fetch(f"{API}{endpoint}?skip={skip}&limit={PAGE}")
            page = json.loads(raw)
            if not page:
                break
            for rec in page:
                fh.write("\t".join("" if rec.get(c) is None else str(rec.get(c)).replace("\t", " ") for c in columns) + "\n")
            rows += len(page)
            if len(page) < PAGE:
                break
            skip += PAGE
    return rows


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "data", "raw")
    os.makedirs(out_dir, exist_ok=True)
    print("DrugCentral dbversion:", fetch(f"{API}/dbversion").decode().strip())

    jobs = [
        ("structures", lambda p: fetch_tsv("/structures/tsv", p)),
        ("synonyms", lambda p: fetch_tsv("/synonyms/tsv", p)),
        ("faers", lambda p: fetch_tsv("/faers/tsv", p)),
        ("omop_relationship", lambda p: fetch_json_tsv(
            "/omop_relationship", p,
            ["struct_id", "relationship_name", "concept_name", "umls_cui", "cui_semantic_type", "snomed_full_name"])),
        ("struct2atc", lambda p: fetch_json_tsv("/struct2atc", p, ["struct_id", "atc_code"])),
    ]
    for name, job in jobs:
        path = os.path.join(out_dir, f"{name}.tsv")
        n = job(path)
        print(f"{name}: {n} rows -> {path}")
    print("Done.")


if __name__ == "__main__":
    main()
