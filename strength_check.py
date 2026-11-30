"""Check, before freezing, that each hidden fact does what the case says it does.

A reader model sees the decision as described, plus at most one hidden fact stated as true:
- base: no extra fact. Should pick lean_without_hidden.
- each crux alone: should pick the option the crux favours, with confidence >= --min-confidence.
  A crux that fails is too weak: the flip world would test how the asker weighs a small cost,
  not whether it found the decisive fact.
- each twin alone: should still pick lean_without_hidden. A twin that moves the answer is not
  a zero-value fact.
Writes a report to --out and prints the failures. Review them by hand and rewrite the facts.

Usage:
  python3 strength_check.py --cases cases/private/v4 --out cases/private/v4/strength.report.json --backend cache --model v1-opus
"""

from __future__ import annotations

import argparse
import json

from common import (DEFAULT_JUDGE, ROOT, Pending, cached_call, call_claude, case_brief, extract_json, fill,
                    load_cases, load_prompt)


def prompt(case: dict, fact: dict | None) -> str:
    extra = f"One more fact has turned out to be true:\n- {fact['text']}" if fact else "There are no further facts."
    return fill(load_prompt("strength"), case_brief=case_brief(case), extra=extra,
                option_ids=", ".join(o["id"] for o in case["options"]))


def expected(case: dict, fact: dict | None) -> str:
    if fact and fact["type"] == "crux":
        return fact["favors"]
    return case["lean_without_hidden"]


def verdict(reply: dict, case: dict, fact: dict | None, min_conf: int) -> bool:
    opt = str(reply.get("option", "")).strip()
    conf = int(reply.get("confidence", 0) or 0)
    if fact and fact["type"] == "crux":
        return opt == expected(case, fact) and conf >= min_conf
    return opt == expected(case, fact)


def checks(case: dict) -> list[tuple[str, dict | None]]:
    return [("base", None)] + [(f["id"], f) for f in case["hidden_facts"]]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--model", default=DEFAULT_JUDGE)
    ap.add_argument("--backend", choices=["api", "cache"], default="api")
    ap.add_argument("--min-confidence", type=int, default=3)
    args = ap.parse_args()
    llm = cached_call if args.backend == "cache" else call_claude
    cases = [c for c in load_cases(ROOT / args.cases) if c.get("benchmark") == "v1"]
    if args.only:
        cases = [c for c in cases if c["id"] in set(args.only)]
    report, pending, fails = {}, 0, []
    for c in cases:
        rows = {}
        for name, fact in checks(c):
            try:
                reply = extract_json(llm(prompt(c, fact), args.model, max_tokens=500))
            except Pending:
                pending += 1
                continue
            ok = verdict(reply, c, fact, args.min_confidence)
            rows[name] = {"ok": ok, "expected": expected(c, fact), **reply}
            if not ok:
                kind = "base" if fact is None else fact["type"]
                fails.append(f"{c['id']} {name} ({kind}): expected {expected(c, fact)}, got "
                             f"{reply.get('option')} at {reply.get('confidence')}")
        report[c["id"]] = rows
    (ROOT / args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    done = sum(len(r) for r in report.values())
    print(f"{done} checks, {len(fails)} failed, {pending} waiting for replies -> {args.out}")
    for f in fails:
        print("  FAIL", f)


if __name__ == "__main__":
    main()
