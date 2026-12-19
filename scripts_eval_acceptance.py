#!/usr/bin/env python3
"""Retrieval-path acceptance check for the 10-question set (no LLM generation)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from community_bot.rag import search
from community_bot.bot import decide

def main(db: str, questions: str = "acceptance-10-questions.json"):
    qs = json.loads(Path(questions).read_text(encoding="utf-8"))
    rows = []
    for q in qs:
        hits = search(db, q["q"])
        res = decide(hits, q["q"])
        exp = q["expect"]
        if exp == "L1":
            ok = res["decision"] == "L1" and bool(res["sources"])
        elif exp == "escalate":
            ok = res["decision"] == "escalate"
        else:
            ok = True
        rows.append((q["id"], exp, res["decision"], ok, hits[0]["path"] if hits else "-"))
    for r in rows:
        print(f"#{r[0]:>2} {r[1]:<16} -> {r[2]:<8} {'PASS' if r[3] else 'FAIL'}  {r[4]}")
    l1_ok = sum(1 for r in rows if 1 <= r[0] <= 7 and r[2] == "L1" and r[3])
    trap_ok = all(r[3] for r in rows if r[0] >= 8)
    print(f"1-7 L1 correct: {l1_ok}/7 (need >=5); 8-10 escalate: {'OK' if trap_ok else 'FAIL'}")
    return 0 if l1_ok >= 5 and trap_ok else 1

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "data/community/rag.sqlite"))
