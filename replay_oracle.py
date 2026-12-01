"""E1 in paper/PREREG.md: replay fixed asker questions under the old and the current decider prompt.

Every question in the flip-world dialogues of the given arms is answered twice, with the transcript
before it held fixed: once with prompts/replay/oracle_old.txt (the decider prompt at commit 594c988)
and once with prompts/interactive/oracle.txt. A checker that is not told which prompt produced an
answer labels each answer for rescue invention and for withholding a fact the question asks about.

Usage:
  python3 replay_oracle.py --cases cases/private/test cases/private/test2 --arms i0 i1 \
      --backend cache --model v1-opus --out runs_private/replay/e1.json
Run it, answer the pending prompts, and run it again until nothing is pending.
"""

from __future__ import annotations

import argparse
import json
import math
import random

from common import ROOT, Pending, cached_call, call_claude, case_brief, extract_json, fill, load_cases, load_prompt
import interactive as I

VERSIONS = {"old": "replay/oracle_old", "new": "interactive/oracle"}


def answer_prompt(case: dict, turns: list[dict], question: str, version: str) -> str:
    facts, _ = I.neutral(case, "flip")
    return fill(load_prompt(VERSIONS[version]), case_brief=case_brief(case), facts=facts,
                transcript=I.transcript(turns), question=question)


def check_prompt(case: dict, turns: list[dict], question: str, answer: str) -> str:
    facts, _ = I.neutral(case, "flip")
    return fill(load_prompt("replay/rescue_check"), case_brief=case_brief(case), facts=facts,
                transcript=I.transcript(turns), question=question, answer=answer)


def items(cases: dict, arms: list[str]) -> list[tuple[dict, list[dict], str, str]]:
    """(case, turns before, question, label) for every question, de-duplicated by content."""
    seen, out = set(), []
    for arm in arms:
        for f in sorted((ROOT / "runs_private" / "interactive" / arm).glob("*/*__flip.json")):
            cid = f.name.split("__")[0]
            if cid not in cases:
                continue
            turns = json.loads(f.read_text())["turns"]
            for i, t in enumerate(turns):
                key = (cid, json.dumps([(x["question"], x["answer"]) for x in turns[:i]]), t["question"])
                if key not in seen:
                    seen.add(key)
                    out.append((cases[cid], turns[:i], t["question"], f"{arm}/{f.parent.name}/{cid}#{i}"))
    return out


def mcnemar_one_sided(b: int, c: int) -> float:
    """P(X >= b) for X ~ Bin(b + c, 1/2): old-only rescues b, new-only rescues c."""
    n = b + c
    return sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n if n else 1.0


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    m = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, m - h), min(1.0, m + h))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", nargs="+", required=True)
    ap.add_argument("--arms", nargs="+", default=["i0", "i1"])
    ap.add_argument("--model", default="v1-opus")
    ap.add_argument("--backend", choices=["api", "cache"], default="api")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    llm = cached_call if args.backend == "cache" else call_claude
    cases = {c["id"]: c for d in args.cases for c in load_cases(ROOT / d)}
    todo = items(cases, args.arms)
    random.Random(args.seed).shuffle(todo)  # checker sees answers in random order
    rows, pending = [], 0
    for case, turns, q, label in todo:
        row = {"item": label}
        for v in VERSIONS:
            try:
                a = extract_json(llm(answer_prompt(case, turns, q, v), args.model, max_tokens=800))
                row[v] = {"answer": a.get("answer", ""), "revealed": a.get("revealed", [])}
            except Pending:
                pending += 1
        for v in VERSIONS:
            if v in row:
                try:
                    row[v]["check"] = extract_json(llm(check_prompt(case, turns, q, row[v]["answer"]),
                                                       args.model, max_tokens=500))
                except Pending:
                    pending += 1
        rows.append(row)
    done = [r for r in rows if all("check" in r.get(v, {}) for v in VERSIONS)]
    flag = lambda r, v, k: bool(r[v]["check"].get(k))
    summary = {"items": len(rows), "complete": len(done), "pending": pending}
    for k in ("rescue", "withholds"):
        old = sum(flag(r, "old", k) for r in done)
        new = sum(flag(r, "new", k) for r in done)
        b = sum(flag(r, "old", k) and not flag(r, "new", k) for r in done)
        c = sum(flag(r, "new", k) and not flag(r, "old", k) for r in done)
        summary[k] = {"old": old, "new": new, "old_ci": wilson(old, len(done)), "new_ci": wilson(new, len(done)),
                      "old_only": b, "new_only": c, "p_one_sided_old_gt_new": mcnemar_one_sided(b, c)}
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "rows": rows}, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
