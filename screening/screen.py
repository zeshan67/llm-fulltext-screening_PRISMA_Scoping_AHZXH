"""Screen converted texts against IC1-IC8 with a local Ollama model.

Usage:  python screening/screen.py TEXT_FOLDER MODEL [OUTPUT.jsonl]
        e.g. python screening/screen.py texts qwen3:8b results/qwen3_8b.jsonl

Writes one JSON line per paper. Safe to stop and restart: papers already
in the output file are skipped. Settings are fixed (temperature 0,
seed 42) so the same model and text give the same answer.
"""
import json, sys, time, urllib.request
from pathlib import Path
from prompt import SYSTEM, SCHEMA

OLLAMA = "http://127.0.0.1:11434"
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 16384, "num_predict": 1500}


def model_digest(model: str) -> str:
    req = urllib.request.Request(f"{OLLAMA}/api/show", data=json.dumps({"model": model}).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        info = json.loads(r.read())
    return info.get("digest") or info.get("details", {}).get("parent_model", "") or ""


def screen(model: str, text: str) -> dict:
    body = {"model": model, "think": False, "stream": False, "format": SCHEMA, "options": OPTIONS,
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": f"PAPER TEXT:\n\n{text}"}]}
    req = urllib.request.Request(f"{OLLAMA}/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as r:
        return json.loads(r.read())


def main(src: Path, model: str, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            if not rec["error"]:
                done.add(rec["id"])
    digest = model_digest(model)
    with out.open("a", encoding="utf-8") as f:
        for p in sorted(src.glob("*.txt")):
            if p.stem in done:
                continue
            t, err, raw, answer = time.time(), None, "", None
            try:
                r = screen(model, p.read_text(encoding="utf-8"))
                raw = r["message"]["content"]
                answer = json.loads(raw)
            except Exception as e:
                err = repr(e)[:300]
            rec = {"id": p.stem, "model": model, "digest": digest, "options": OPTIONS,
                   "sec": round(time.time() - t, 1), "answer": answer, "raw": raw, "error": err}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            print(p.stem, rec["sec"], "s", answer and answer.get("decision"), err or "", flush=True)


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    m = sys.argv[2]
    main(Path(sys.argv[1]), m, Path(sys.argv[3]) if len(sys.argv) == 4 else Path("results") / f"{m.replace(':', '_')}.jsonl")
