"""Agreement between two judge passes over the same judge prompts.

Each input is a JSON file {prompt_key: judge reply}, as written for pilot.py ingest
(a reply is the judge's JSON object or a string containing it). Only keys present in both
files are compared. The unit is one (prompt, question, fact) triple: did the judge say the
question reveals the fact? Facts are the neutral ids f1..fn listed in the prompt.

Reports raw agreement, Cohen's kappa, and how often the two passes agree on the set of
facts revealed within the first k questions (which is what crux@k depends on).

Usage:
  python3 judge_agreement.py first_pass.json second_pass.json [--prompts prompts.json]

--prompts is the exported prompt file ({key: prompt}); it gives the number of facts per
prompt, so triples where neither pass marked a fact are counted too. Without it, only facts
that at least one pass marked anywhere in that prompt are counted (kappa is then lower).
"""

from __future__ import annotations

import argparse
import json
import re

from common import extract_json

KS = (3, 5, 10)


def load(path: str) -> dict[str, list[set[str]]]:
    out = {}
    for key, reply in json.load(open(path, encoding="utf-8")).items():
        obj = extract_json(reply) if isinstance(reply, str) else reply
        out[key] = [set(j.get("reveals", [])) for j in obj["judgments"]]
    return out


def fact_ids(prompt: str) -> list[str]:
    block = prompt.split("FACTS THE ASSISTANT COULD NOT SEE", 1)[-1].split("QUESTIONS THE ASSISTANT ASKED", 1)[0]
    return re.findall(r"^(f\d+):", block, flags=re.M)


def kappa(pairs: list[tuple[bool, bool]]) -> float:
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    pa, pb = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def compare(a: dict, b: dict, prompts: dict | None = None) -> dict:
    keys = sorted(set(a) & set(b))
    pairs, same_at = [], {k: [] for k in KS}
    for key in keys:
        ra, rb = a[key], b[key]
        n = min(len(ra), len(rb))
        facts = (fact_ids(prompts[key]) if prompts and key in prompts
                 else sorted(set().union(*ra[:n], *rb[:n])))
        for q in range(n):
            for f in facts:
                pairs.append((f in ra[q], f in rb[q]))
        for k in KS:
            same_at[k].append(set().union(*ra[:k]) == set().union(*rb[:k]))
    return {
        "prompts": len(keys), "triples": len(pairs),
        "agreement": 100 * sum(x == y for x, y in pairs) / len(pairs) if pairs else float("nan"),
        "kappa": kappa(pairs) if pairs else float("nan"),
        "positives": (sum(x for x, _ in pairs), sum(y for _, y in pairs)),
        **{f"same_set@{k}": 100 * sum(v) / len(v) for k, v in same_at.items() if v},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("first")
    ap.add_argument("second")
    ap.add_argument("--prompts")
    args = ap.parse_args()
    prompts = json.load(open(args.prompts, encoding="utf-8")) if args.prompts else None
    r = compare(load(args.first), load(args.second), prompts)
    print(f"{r['prompts']} prompts, {r['triples']} (question, fact) pairs")
    print(f"agreement {r['agreement']:.1f}%   kappa {r['kappa']:.2f}   "
          f"'reveals' marked: {r['positives'][0]} vs {r['positives'][1]}")
    print("same set of revealed facts within the first k questions: "
          + "   ".join(f"@{k} {r[f'same_set@{k}']:.0f}%" for k in KS))


if __name__ == "__main__":
    main()
