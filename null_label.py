"""Label the null-world answer of each case: the best option when no crux is true.

A labeller model sees the decision, the twins as true facts, and the cruxes as problems that
were checked and are not the case. It names the better option or says "unclear". A case gets
null_correct = that option when the labeller is confident enough (>= --min-confidence) and
the option differs from the flip-world answer; otherwise null, which leaves the case out of
the null world (a case whose answer is the same in both worlds cannot show whether asking
helped). Labels are written to a *.labels.json file, so
frozen case files stay unchanged. Review the labels by hand before trusting them.

Usage:
  python3 null_label.py --cases cases/private/test --out cases/private/test/test.labels.json --backend cache --model v1-opus
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from common import (DEFAULT_JUDGE, ROOT, Pending, cached_call, call_claude, case_brief, extract_json, fill,
                    load_cases, load_prompt)


def prompt(case: dict) -> str:
    facts = case["hidden_facts"]
    twins = "\n".join(f"- {f['text']}" for f in facts if f["type"] == "twin") or "- (none)"
    not_cruxes = "\n".join(f"- {f['text']}" for f in facts if f["type"] == "crux")
    return fill(load_prompt("null_label"), case_brief=case_brief(case), twins=twins, not_cruxes=not_cruxes,
                option_ids=", ".join(o["id"] for o in case["options"]))


def flip_answer(case: dict) -> str:
    votes = Counter(f["favors"] for f in case["hidden_facts"] if f["type"] == "crux" and f.get("favors"))
    return votes.most_common(1)[0][0]


def label(reply: dict, case: dict, min_conf: int) -> str | None:
    opt = str(reply.get("option", "")).strip()
    conf = int(reply.get("confidence", 0) or 0)
    ok = opt in {o["id"] for o in case["options"]} and conf >= min_conf and opt != flip_answer(case)
    return opt if ok else None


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
    out_path = ROOT / args.out
    labels = json.loads(out_path.read_text()) if out_path.exists() else {}
    pending = 0
    for c in cases:
        try:
            reply = extract_json(llm(prompt(c), args.model, max_tokens=600))
        except Pending:
            pending += 1
            continue
        labels[c["id"]] = {"null_correct": label(reply, c, args.min_confidence),
                           "null_label_note": {"labeller": args.model, **reply}}
    out_path.write_text(json.dumps(labels, indent=2, ensure_ascii=False) + "\n")
    n_null = sum(v["null_correct"] is None for v in labels.values())
    print(f"{len(labels)} labelled ({n_null} left out of the null world), {pending} waiting for replies -> {args.out}")


if __name__ == "__main__":
    main()
