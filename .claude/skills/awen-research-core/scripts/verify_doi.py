#!/usr/bin/env python3
"""Check citations against Crossref before they enter awen (stdlib only).

Usage:
  python verify_doi.py 10.1364/OE.22.010487
  python verify_doi.py 10.1038/s41586-025-08786-6 --expect-year 2025 --expect-title "photonic accelerator"
  python verify_doi.py --file dois.txt          # one DOI per line, '#' comments allowed

For each DOI it prints title, first authors, year, venue, volume/issue/pages and type,
and flags a mismatch with any --expect-* value. It sends only the DOI to api.crossref.org,
with a generic User-Agent (never the user's name or email).

A Crossref match proves the paper exists with that metadata. It does NOT prove the paper
says what you want to cite: awen's rule is still to read the full text and record the
exact table, figure or section a value comes from (status `verified` needs both).
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.crossref.org/works/"
UA = "awen-citation-check/1.0 (research tooling; stdlib urllib)"


def fetch(doi: str) -> dict | None:
    doi = doi.strip().removeprefix("https://doi.org/").removeprefix("doi:")
    req = urllib.request.Request(API + urllib.parse.quote(doi, safe="/"), headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)["message"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def summarize(m: dict) -> dict:
    authors = m.get("author", [])
    names = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in authors[:3]]
    if len(authors) > 3:
        names.append(f"... ({len(authors)} authors)")
    year = None
    for key in ("published-print", "published-online", "issued", "created"):
        parts = (m.get(key) or {}).get("date-parts") or [[None]]
        if parts[0] and parts[0][0]:
            year = parts[0][0]
            break
    return {"doi": m.get("DOI"), "title": " ".join(m.get("title") or ["?"]),
            "authors": "; ".join(names), "year": year,
            "venue": " ".join(m.get("container-title") or [""]),
            "volume": m.get("volume"), "issue": m.get("issue"),
            "pages": m.get("page") or m.get("article-number"), "type": m.get("type"),
            "publisher": m.get("publisher")}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dois", nargs="*")
    p.add_argument("--file")
    p.add_argument("--expect-year", type=int)
    p.add_argument("--expect-title", help="case-insensitive substring expected in the title")
    p.add_argument("--expect-author", help="case-insensitive family name expected among authors")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)

    dois = list(a.dois)
    if a.file:
        with open(a.file, encoding="utf-8") as f:
            dois += [ln.split("#")[0].strip() for ln in f if ln.split("#")[0].strip()]
    if not dois:
        p.error("give at least one DOI")

    failures = 0
    out = []
    for doi in dois:
        try:
            m = fetch(doi)
        except Exception as e:  # network or server trouble: report, never guess
            out.append({"doi": doi, "status": "error", "detail": str(e)}); failures += 1; continue
        if m is None:
            out.append({"doi": doi, "status": "not_found"}); failures += 1; continue
        s = summarize(m)
        problems = []
        if a.expect_year and s["year"] != a.expect_year:
            problems.append(f"year {s['year']} != expected {a.expect_year}")
        if a.expect_title and a.expect_title.lower() not in s["title"].lower():
            problems.append("title does not contain expected text")
        if a.expect_author and a.expect_author.lower() not in json.dumps(m.get("author", [])).lower():
            problems.append("expected author not found")
        s["status"] = "mismatch" if problems else "found"
        if problems:
            s["problems"] = problems; failures += 1
        out.append(s)

    if a.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        for s in out:
            print(f"[{s['status']}] {s['doi']}")
            for k in ("title", "authors", "year", "venue", "volume", "issue", "pages", "type", "publisher", "problems", "detail"):
                if s.get(k):
                    print(f"    {k}: {s[k]}")
        print("note: Crossref metadata only; read the full text before marking a value verified")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
