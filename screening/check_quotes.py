"""Check every model quote against the paper text and write a review table.

Usage:  python screening/check_quotes.py RESULTS.jsonl TEXT_FOLDER OUTPUT.csv

The model must quote the paper for each criterion. About 1 in 6 quotes in
testing was not word-for-word, so each one is checked here. A quote that
is not found is flagged "NOT FOUND" for the reviewer to look at.
"""
import csv, json, re, sys
from pathlib import Path

CRIT = [f"IC{i}" for i in range(1, 9)]


def norm(s: str) -> str:
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = re.sub(r"-\s*\n\s*", "", s)  # words split across lines
    return re.sub(r"\W+", " ", s).lower().strip()


def main(results: Path, src: Path, out: Path) -> None:
    rows = []
    for line in results.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        a = rec.get("answer") or {}
        txt_path = src / f"{rec['id']}.txt"
        text = norm(txt_path.read_text(encoding="utf-8")) if txt_path.exists() else ""
        row = {"id": rec["id"], "model": rec["model"], "decision": a.get("decision", ""),
               "code": a.get("code", ""), "error": rec.get("error") or ""}
        bad = 0
        for c in CRIT:
            item = a.get(c) or {}
            q = item.get("quote", "")
            found = bool(q) and norm(q) in text
            if q and not found:
                bad += 1
            row[f"{c}_status"] = item.get("status", "")
            row[f"{c}_quote_check"] = "" if not q else ("ok" if found else "NOT FOUND")
            row[f"{c}_quote"] = q
        row["quotes_not_found"] = bad
        rows.append(row)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} papers, {sum(r['quotes_not_found'] > 0 for r in rows)} with a quote not found -> {out}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
