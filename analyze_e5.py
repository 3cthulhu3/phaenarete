"""E5 analysis: i0, i1 and i2 on a frozen case set, by stratum and world.

Reads finished interactive runs and the cached decider audit. Prints, for each arm:
accuracy by world with Wilson intervals, by stratum (case-id prefix), questions asked,
and paired comparisons between arms on the same (case, world) cells. Then repeats the
table without dialogues whose decider broke a rule, as the pre-registration asks.

    python3 analyze_e5.py --cases cases/private/v4 [--checker v1-opus] [--json out.json]
"""
from __future__ import annotations

import argparse
import json

import interactive as I
from common import ROOT, Pending, cached_call, extract_json, load_cases
from replay_oracle import mcnemar_one_sided, wilson


def flagged_dialogues(states: list[dict], cases: dict, checker: str) -> tuple[set, int]:
    bad, pending = set(), 0
    for s in states:
        case = cases[s["case_id"]]
        _, mapping = I.neutral(case, s["world"])
        back = {v: k for k, v in mapping.items()}
        for i, t in enumerate(s["turns"]):
            try:
                r = extract_json(cached_call(I.check_prompt(case, s["world"], s["turns"][:i], t["question"], t["answer"],
                                                            [back[x] for x in t["revealed"]]), checker, max_tokens=400))
            except Pending:
                pending += 1
                continue
            if not r.get("ok", True):
                bad.add((s["arm"], s["case_id"], s["world"]))
    return bad, pending


def stratum(case_id: str) -> str:
    return case_id.split("-", 1)[0]


def cell(ok: list[bool]) -> str:
    k, n = sum(ok), len(ok)
    if not n:
        return "    -"
    lo, hi = wilson(k, n)
    return f"{100 * k / n:5.1f} [{100 * lo:4.1f}, {100 * hi:5.1f}] n={n}"


def table(states: list[dict], label: str) -> dict:
    out = {}
    print(f"\n== {label} ==")
    arms = sorted({s["arm"] for s in states})
    strata = sorted({stratum(s["case_id"]) for s in states})
    for arm in arms:
        ss = [s for s in states if s["arm"] == arm]
        row = {}
        for w in I.WORLDS:
            ok = [s["decision"]["option"] == s["correct"] for s in ss if s["world"] == w]
            row[w] = (sum(ok), len(ok))
            print(f"{arm} {w:5} all  {cell(ok)}")
            for st in strata:
                ok_s = [s["decision"]["option"] == s["correct"] for s in ss
                        if s["world"] == w and stratum(s["case_id"]) == st]
                row[f"{w}_{st}"] = (sum(ok_s), len(ok_s))
                print(f"{arm} {w:5} {st:4} {cell(ok_s)}")
        for w in I.WORLDS:
            q = [len(s["turns"]) for s in ss if s["world"] == w]
            zero = sum(1 for x in q if x == 0)
            row[f"questions_{w}"] = sum(q) / len(q) if q else None
            print(f"{arm} {w:5} questions {sum(q) / len(q):.2f}, none asked in {zero}/{len(q)}")
        out[arm] = row
    key = lambda s: (s["case_id"], s["world"])
    by = {arm: {key(s): s["decision"]["option"] == s["correct"] for s in states if s["arm"] == arm} for arm in arms}
    for a, b in [("i1", "i0"), ("i2", "i0"), ("i2", "i1")]:
        if a not in by or b not in by:
            continue
        for w in I.WORLDS:
            common = [k for k in by[a] if k in by[b] and k[1] == w]
            wins = sum(by[a][k] and not by[b][k] for k in common)
            losses = sum(by[b][k] and not by[a][k] for k in common)
            p = mcnemar_one_sided(wins, losses)
            out[f"{a}_vs_{b}_{w}"] = {"n": len(common), "a_only": wins, "b_only": losses, "p_one_sided": p}
            print(f"{a} vs {b} {w:5}: {a} right only {wins}, {b} right only {losses}, n={len(common)}, "
                  f"exact one-sided p={p:.4f} (exploratory)")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--checker", default="v1-opus")
    ap.add_argument("--json")
    args = ap.parse_args()
    cases = {c["id"]: c for c in load_cases(ROOT / args.cases)}
    states = I.load_states(cases)
    for s in states:
        s["correct"] = I.correct_option(cases[s["case_id"]], s["world"])
    states = [s for s in states if s["correct"] is not None]
    bad, pending = flagged_dialogues(states, cases, args.checker)
    print(f"{len(states)} dialogues; audit: {len(bad)} with a rule break, {pending} answers not yet checked")
    for b in sorted(bad):
        print("  flagged:", *b)
    res = {"all": table(states, "all dialogues"),
           "clean": table([s for s in states if (s["arm"], s["case_id"], s["world"]) not in bad],
                          "without flagged dialogues"),
           "flagged": sorted(bad), "pending": pending}
    if args.json:
        (ROOT / args.json).write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
