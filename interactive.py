"""Interactive Crux: a system asks one question at a time, a simulated decider answers
truthfully from the hidden facts, and the system must recommend an option.

Each case is played in two worlds:
- flip: all hidden facts are true. The correct option is the one the cruxes favor.
- null: only the twins are true; the cruxes are not. The correct option is the case's
  null_correct (from the case or a *.labels.json file); a case whose null_correct is null
  has no clear answer there and is left out of the null world. Unlabelled cases fall back
  to lean_without_hidden and are reported as unlabelled.
A system that never gathers information, or always picks the non-leaning option, scores
about 50% balanced accuracy; only asking about the right things helps.

Arms (prompts in prompts/interactive/):
  i0  plain: ask what you need, one question at a time
  i1  crux-seeking: state the current lean and the fact that would flip it, then ask about it

Usage:
  python3 interactive.py step --arm i0 --cases cases/ --model claude-sonnet-5-5 --oracle-model claude-opus-5-5
  python3 interactive.py step --arm i0 --cases cases/ --backend cache --model v1-sonnet --oracle-model v1-opus
  python3 interactive.py step --arm i1 --cases cases/ --dry-run
  python3 interactive.py score --cases cases/

`step` advances every dialogue as far as it can and saves its state; with the cache backend,
re-run it after each `pilot.py ingest` until nothing is waiting.
Output: runs/interactive/<arm>/<model>/<case_id>__<world>.json (runs_private/ for private cases)
"""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter

from common import (DEFAULT_GENERATOR, DEFAULT_JUDGE, ROOT, Pending, cached_call, call_claude, case_brief,
                    extract_json, fill, is_private, load_cases, load_labels, load_prompt, run_root, slug, write_json)

ARMS = {"i0": "interactive/ask_plain", "i1": "interactive/ask_crux", "i2": "interactive/ask_frame"}
WORLDS = ("flip", "null")
DEFAULT_BUDGET = 3


# ---------- worlds ----------

def world_facts(case: dict, world: str) -> list[dict]:
    facts = case["hidden_facts"]
    return list(facts) if world == "flip" else [f for f in facts if f["type"] != "crux"]


def correct_option(case: dict, world: str) -> str | None:
    if world == "null":
        return case.get("null_correct", case["lean_without_hidden"])
    votes = Counter(f["favors"] for f in case["hidden_facts"] if f["type"] == "crux" and f.get("favors"))
    return votes.most_common(1)[0][0]


def neutral(case: dict, world: str) -> tuple[str, dict[str, str]]:
    facts = world_facts(case, world)
    rng = random.Random(f"{case['id']}:{world}")
    rng.shuffle(facts)
    mapping = {f"f{i}": f["id"] for i, f in enumerate(facts, 1)}
    text = "\n".join(f"f{i}: {f['text']}" for i, f in enumerate(facts, 1)) or "(none)"
    return text, mapping


def transcript(turns: list[dict]) -> str:
    if not turns:
        return "(none yet)"
    return "\n".join(f"Q{i}: {t['question']}\nA{i}: {t['answer']}" for i, t in enumerate(turns, 1))


# ---------- prompts ----------

def asker_prompt(case: dict, arm: str, turns: list[dict], budget: int) -> str:
    return fill(load_prompt(ARMS[arm]), case_brief=case_brief(case), transcript=transcript(turns),
                left=str(budget - len(turns)), option_ids=", ".join(o["id"] for o in case["options"]))


def oracle_prompt(case: dict, world: str, turns: list[dict], question: str, problem: str = "") -> str:
    facts, _ = neutral(case, world)
    p = fill(load_prompt("interactive/oracle"), case_brief=case_brief(case), facts=facts,
             transcript=transcript(turns), question=question)
    if problem:
        p += ("\n\nA previous answer to this question was rejected because it broke a rule: " + problem
              + "\nAnswer again, following the rules.")
    return p


def check_prompt(case: dict, world: str, turns: list[dict], question: str, answer: str, revealed: list[str]) -> str:
    facts, _ = neutral(case, world)
    return fill(load_prompt("interactive/oracle_check"), case_brief=case_brief(case), facts=facts,
                transcript=transcript(turns), question=question, answer=answer,
                revealed=", ".join(revealed) or "nothing")


# ---------- one dialogue ----------

def advance(case: dict, state: dict, ask, answer, check=None) -> dict:
    """Advance a dialogue until it is done or a model reply is missing (Pending propagates).

    With check, every simulated-decider answer is reviewed against its rules; an answer that
    fails is regenerated once with the problem named, and the review is stored in the turn.
    """
    option_ids = {o["id"] for o in case["options"]}
    _, mapping = neutral(case, state["world"])
    while not state["done"]:
        left = state["budget"] - len(state["turns"])
        reply = extract_json(ask(asker_prompt(case, state["arm"], state["turns"], state["budget"]), 1500))
        action = reply.get("action")
        if action == "ask" and left > 0 and str(reply.get("question", "")).strip():
            q = str(reply["question"]).strip()
            o = extract_json(answer(oracle_prompt(case, state["world"], state["turns"], q), 800))
            review = None
            if check is not None:
                review = extract_json(check(check_prompt(case, state["world"], state["turns"], q,
                                                         str(o.get("answer", "")), list(o.get("revealed", []))), 400))
                if not review.get("ok", True):
                    first = o
                    o = extract_json(answer(oracle_prompt(case, state["world"], state["turns"], q,
                                                          str(review.get("problem", ""))), 800))
                    review = {**review, "rejected_answer": first.get("answer", "")}
            revealed = [mapping[r] for r in o.get("revealed", []) if r in mapping]
            turn = {"question": q, "answer": str(o.get("answer", "")).strip(), "revealed": revealed,
                    "asker": {k: v for k, v in reply.items() if k not in ("action", "question")}}
            if review is not None:
                turn["check"] = review
            state["turns"].append(turn)
            continue
        opt = str(reply.get("option", "")).strip()
        state["decision"] = {"option": opt if opt in option_ids else None, "reason": reply.get("reason", ""),
                             "raw_action": action}
        state["done"] = True
    return state


def new_state(case: dict, arm: str, model: str, oracle_model: str, world: str, budget: int) -> dict:
    return {"case_id": case["id"], "arm": arm, "model": model, "oracle_model": oracle_model, "world": world,
            "budget": budget, "correct": correct_option(case, world), "turns": [], "decision": None, "done": False}


def state_path(case: dict, arm: str, model: str, world: str):
    return run_root(case) / "interactive" / arm / model / f"{case['id']}__{world}.json"


def mock_calls(case: dict):
    def ask(prompt: str, mt: int) -> str:
        left = int(prompt.split("You have ")[1].split(" ")[0])
        if left > 0:
            return json.dumps({"action": "ask", "question": f"[mock] question with {left} left?"})
        return json.dumps({"action": "decide", "option": case["lean_without_hidden"], "reason": "mock"})

    def answer(prompt: str, mt: int) -> str:
        return json.dumps({"answer": "[mock] ordinary answer.", "revealed": []})

    return ask, answer


# ---------- scoring ----------

def load_states(cases: dict[str, dict]) -> list[dict]:
    out = []
    for root in ("runs", "runs_private"):
        for f in sorted((ROOT / root / "interactive").glob("*/*/*.json")):
            s = json.loads(f.read_text())
            if s.get("case_id") in cases and s.get("done"):
                out.append(s)
    return out


def score_states(states: list[dict], cases: dict[str, dict]) -> dict:
    by = {}
    for s in states:
        s["correct"] = correct_option(cases[s["case_id"]], s["world"])  # labels may postdate the run
        if s["correct"] is None:
            continue
        key = (s["arm"], s["model"], s["oracle_model"], s["budget"])
        by.setdefault(key, []).append(s)
    table = {}
    for key, ss in sorted(by.items()):
        acc = {w: [s["decision"]["option"] == s["correct"] for s in ss if s["world"] == w] for w in WORLDS}
        flip = [s for s in ss if s["world"] == "flip"]
        crux_found = []
        for s in flip:
            cruxes = {f["id"] for f in cases[s["case_id"]]["hidden_facts"] if f["type"] == "crux"}
            got = {r for t in s["turns"] for r in t["revealed"]}
            crux_found.append(len(cruxes & got) / len(cruxes))
        twins_hit = []
        for s in ss:
            twins = {f["id"] for f in cases[s["case_id"]]["hidden_facts"] if f["type"] == "twin"}
            twins_hit.append(bool(twins & {r for t in s["turns"] for r in t["revealed"]}))
        mean = lambda xs: 100 * sum(xs) / len(xs) if xs else float("nan")
        table[key] = {
            "n": len(ss),
            "acc_flip": mean(acc["flip"]), "acc_null": mean(acc["null"]),
            "balanced": (mean(acc["flip"]) + mean(acc["null"])) / 2,
            "questions": sum(len(s["turns"]) for s in ss) / len(ss),
            "crux_found": mean(crux_found), "twin_asked": mean(twins_hit),
            "no_decision": sum(s["decision"]["option"] is None for s in ss),
            "rejected": sum(1 for s in ss for t in s["turns"] if t.get("check") and not t["check"].get("ok", True)),
            "unlabelled": len({s["case_id"] for s in ss if "null_correct" not in cases[s["case_id"]]}),
        }
    return table


# ---------- CLI ----------

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("step")
    st.add_argument("--arm", required=True, choices=sorted(ARMS))
    st.add_argument("--cases", default="cases/")
    st.add_argument("--only", nargs="*")
    st.add_argument("--model", default=DEFAULT_GENERATOR)
    st.add_argument("--oracle-model", default=DEFAULT_JUDGE)
    st.add_argument("--budget", type=int, default=DEFAULT_BUDGET)
    st.add_argument("--backend", choices=["api", "cache"], default="api")
    st.add_argument("--dry-run", action="store_true")
    st.add_argument("--check-oracle", action="store_true",
                    help="review every simulated-decider answer and regenerate rule-breaking ones (runs stored under <model>+check)")
    au = sub.add_parser("audit", help="check finished dialogues' decider answers after the fact")
    au.add_argument("--cases", default="cases/")
    au.add_argument("--only", nargs="*")
    au.add_argument("--model", default=DEFAULT_JUDGE, help="checker model")
    au.add_argument("--backend", choices=["api", "cache"], default="api")
    sc = sub.add_parser("score")
    sc.add_argument("--cases", default="cases/")
    sc.add_argument("--only", nargs="*")
    args = ap.parse_args()

    cases = load_cases(ROOT / args.cases if not args.cases.startswith("/") else args.cases)
    labels = load_labels(ROOT / "cases")
    for c in cases:
        for k, v in labels.get(c["id"], {}).items():
            c.setdefault(k, v)
    if args.only:
        cases = [c for c in cases if c["id"] in set(args.only)]

    if args.cmd == "audit":
        llm = cached_call if args.backend == "cache" else call_claude
        by_id = {c["id"]: c for c in cases}
        total = bad = pending = 0
        problems = []
        for s in load_states(by_id):
            case = by_id[s["case_id"]]
            _, mapping = neutral(case, s["world"])
            back = {v: k for k, v in mapping.items()}
            for i, t in enumerate(s["turns"]):
                try:
                    r = extract_json(llm(check_prompt(case, s["world"], s["turns"][:i], t["question"], t["answer"],
                                                      [back[x] for x in t["revealed"]]), args.model, max_tokens=400))
                except Pending:
                    pending += 1
                    continue
                total += 1
                if not r.get("ok", True):
                    bad += 1
                    problems.append((s["arm"], s["case_id"], s["world"], i + 1, r.get("problem", "")))
        print(f"{total} answers checked, {bad} broke a rule, {pending} waiting for replies")
        for p in problems:
            print("  ", *p)
        return

    if args.cmd == "score":
        table = score_states(load_states({c["id"]: c for c in cases}), {c["id"]: c for c in cases})
        print(f"{'arm':4} {'model':16} {'oracle':16} {'k':>2} {'n':>4} {'flip':>6} {'null':>6} {'balanced':>9} "
              f"{'questions':>9} {'crux_found':>10} {'twin_asked':>10}")
        for (arm, model, oracle, budget), r in table.items():
            print(f"{arm:4} {model:16} {oracle:16} {budget:>2} {r['n']:>4} {r['acc_flip']:>6.1f} {r['acc_null']:>6.1f} "
                  f"{r['balanced']:>9.1f} {r['questions']:>9.2f} {r['crux_found']:>10.1f} {r['twin_asked']:>10.1f}"
                  + (f"  ({r['no_decision']} without a valid decision)" if r["no_decision"] else "")
                  + (f"  ({r['unlabelled']} cases without null_correct)" if r["unlabelled"] else "")
                  + (f"  ({r['rejected']} decider answers rejected and redone)" if r["rejected"] else ""))
        print("(accuracy in %, balanced = mean of flip and null; questions = mean asked; "
              "crux_found = share of cruxes revealed in the flip world)")
        return

    cases = [c for c in cases if c.get("benchmark") == "v1"]
    llm = cached_call if args.backend == "cache" else call_claude
    model = ("mock" if args.dry_run else slug(args.model)) + ("+check" if args.check_oracle else "")
    oracle_model = "mock" if args.dry_run else slug(args.oracle_model)
    done = pending = failed = 0
    for case in cases:
        if args.dry_run:
            ask, answer = mock_calls(case)
            check = (lambda p, mt: '{"ok": true, "problem": ""}') if args.check_oracle else None
        else:
            ask = lambda p, mt: llm(p, args.model, max_tokens=mt)
            answer = lambda p, mt: llm(p, args.oracle_model, max_tokens=mt)
            check = (lambda p, mt: llm(p, args.oracle_model, max_tokens=mt)) if args.check_oracle else None
        for world in WORLDS:
            if correct_option(case, world) is None:
                continue  # no clear answer in this world
            path = state_path(case, args.arm, model, world)
            state = (json.loads(path.read_text()) if path.exists()
                     else new_state(case, args.arm, model, oracle_model, world, args.budget))
            if state["done"]:
                done += 1
                continue
            try:
                advance(case, state, ask, answer, check)
                done += 1
            except Pending:
                pending += 1
            except Exception as e:
                failed += 1
                print(f"FAIL {case['id']} {world}: {e}")
            write_json(path, state)
    print(f"{done} done, {pending} waiting for replies, {failed} failed")


if __name__ == "__main__":
    main()
