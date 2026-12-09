# Phaenarete · Crux

[![tests](https://github.com/3cthulhu3/phaenarete/actions/workflows/tests.yml/badge.svg)](https://github.com/3cthulhu3/phaenarete/actions/workflows/tests.yml)

Phaenarete finds the questions worth answering before a decision. The name is Socrates' mother, a midwife: in Plato's *Theaetetus* he calls his method midwifery, helping others give birth to ideas rather than handing them answers.

**Crux** is the benchmark. In textual criticism a *crux interpretum* is the point on which a whole reading turns; here a crux is a hidden fact that turns a decision. Each case hides cruxes (facts that change which option is best for the stated goal) next to **twins** (facts of the same shape and topic that change nothing). A system scores by asking, early, the questions that would reveal the cruxes and not the twins. The design is adapted from Ask2Decide (arXiv 2611.13015).

## Where it stands

Two pipeline designs have lost to a single plain prompt ("the 10 most important questions before I decide"). On 14 development cases the plain prompt reveals 93% of cruxes within ten questions; pipeline v1 reveals 68%. Three private test sets have been frozen (their hashes are in RESULTS.md): 10 cases from public investigation reports, 13 written for indirection across eight domains, and 15 with every crux outside the decision's frame (lost in a workspace reset; its results are recorded but cannot be re-checked). An interactive version of Crux exists, with explicit null-world answers and a check on the simulated decider. The full record, with confidence intervals and error analysis, is in [RESULTS.md](RESULTS.md).

What has held up so far:
- **Twins work.** Plausible zero-value facts make discrimination measurable: arms do ask about them (twin rate 10–17% at five questions).
- **The bottleneck is whether to ask, not what to ask, and a prompt moves it.** On test set v4, where every case passed the strength checks, the same model lists a crux among its first five questions in 89% of cases. In conversation, though, it asks any question at all in only 9 of 37 cases, and each of those 9 single questions found a crux. Asked first to state its lean and what would change it, the asker is right in the flip world in 92% of cases rather than 30%, and in the null world in 87–92% rather than 95%. This result was predicted, and the prediction archived, before the run. Its remaining misses are early stops after one or two questions.
- **Being outside the frame is not enough to make a crux hard.** When the context states a reassurance, models question its source with their first questions. The cruxes no arm found in test sets v1 and v2 were about topics the context did not raise at all; but in test set v3, written so that every crux lay outside the frame, most cruxes were found with the first question. What makes a crux hard is still an open question.
- **Adding stages in front of the question writer has hurt.** v0 spread questions over a quota of question types; v1's premortem turned questions into mitigation of the leaning option instead of tests of the choice.
- **Before v4, no asking style had a demonstrated edge.** A crux-seeking asker (i1) beat a plain one (i0) on test sets v1 and v2, mostly because in the null world i0 more often ended on the cautious option after one unremarkable answer. A later check found that in most of those cases the visible context alone already leans cautious, so this may be a sensible default rather than drift; on v3 it did not recur and i0 scored slightly higher. Pooled over three sets the difference is 5 dialogues to 3 (p ≈ 0.73). A third asker (i2) told to look outside the decision's framing did no better than i1 on v3. The judge agrees with itself (kappa 0.92) and with one human labeller on 40 pairs (kappa 0.67); where they differ the judge is always the stricter, so crux rates are if anything underestimates.
- **The simulated decider's inventions are rarer than first thought.** v3's misses were put down to the decider inventing ways around a crux and to weak cruxes; a pre-registered replay of 65 questions found such an invention in one answer under either prompt, so the first explanation is unconfirmed.

A strength check now runs before freezing: on the used test sets the cruxes are strong (44 of 46 flip the decision alone), but in 16 of 23 cases the visible context alone already leans to the cautious option, so new cases must pass a context check too. The simulated decider may no longer invent a way around a stated problem.

Archived releases: [doi:10.5281/zenodo.24943159](https://doi.org/10.5281/zenodo.24943159) (v0.4.0, pre-registration and theory before E5).

Work toward a paper is planned in [paper/PLAN.md](paper/PLAN.md); hypotheses for the next test set are pre-registered in [paper/PREREG.md](paper/PREREG.md); the working theory and its predictions are in [paper/THEORY.md](paper/THEORY.md).

Next: a confirmatory test set (v5) that manipulates stakes and permission separately, to tell whether the plain asker is silent because asking seems worth little or because asking seems impolite; licensing cases, where ruling a problem out is what lets the decider act; and more human labellers so the judge can be compared with agreement between people.

## Layout

```
case.schema.json     case format (cruxes, twins, visible context)
CASES.md             how to write a case (rules for v1)
cases/seed.json      12 synthetic v0 seed cases
cases/v1/            v1 synthetic cases, including 4 held out from pipeline v1 design
cases/TEMPLATE.json  starting point for a new case
cases/private/       cases adapted from real accounts; cases/private/test/ is the frozen test set (git-ignored)
prompts/b0.txt       plain baseline: "10 most important questions"
prompts/b1.txt       same, with a taxonomy of question types in the prompt
prompts/judge.txt    judge prompt (sees hidden facts under neutral ids)
prompts/pipeline/    prompts of pipeline v0 (parse, generate, critic)
prompts/pipeline1/   prompts of pipeline v1 (map, ask)
prompts/interactive/ asker prompts (i0, i1) and the simulated decider (oracle)
pipeline.py          pipeline v0: three model stages + deterministic selection
pipeline1.py         pipeline v1: map -> ask
run_arm.py           generates questions for one arm (b0, b1, phaenarete, phaenarete1)
judge.py             judges which hidden facts each question would reveal
score.py             metrics, per-category view, paired comparison with bootstrap CI
difficulty.py        per-case check: is a case too easy for every arm?
interactive.py       interactive Crux: one question at a time, simulated decider, flip and null worlds
judge_agreement.py   agreement between two judge passes (raw, kappa, same set at k)
null_label.py        labels each case's null-world answer with a labeller model (*.labels.json)
validate_cases.py    checks cases against the schema and the v1 rules
pilot.py             export prompts / ingest replies for the prompt-cache backend
inspect_run.py       readable view of one run with its judge results
tests/               unit tests
RESULTS.md           dated results log
```

Python 3.10+, standard library only.

## Run

```bash
export ANTHROPIC_API_KEY=...
python3 validate_cases.py cases/
python3 run_arm.py --arm b0 --cases cases/
python3 run_arm.py --arm phaenarete1 --cases cases/
python3 judge.py --arm b0 --gen-model claude-sonnet-5-5 --cases cases/
python3 judge.py --arm phaenarete1 --gen-model claude-sonnet-5-5 --cases cases/
python3 score.py --cases cases/ --compare b0 phaenarete1
python3 difficulty.py --gen-model claude-sonnet-5-5 --judge-model claude-opus-5-5 --k 5
```

Add `--dry-run` to `run_arm.py` and `judge.py` to test the plumbing without API calls (mock numbers mean nothing). Use `--samples 3` on `run_arm.py` to measure run-to-run variance. Unit tests: `python3 -m unittest discover tests`.

### Without an API key (prompt cache)

Add `--backend cache` to `run_arm.py` and `judge.py`. Each missing model reply is written to `cache/pending/`; `python3 pilot.py export --name <name>` collects them into `pilot/<name>_part1.json` ({key: prompt}). Answer the prompts by any means (another chat, a person), save `{key: reply}` as JSON, run `python3 pilot.py ingest <file>`, and re-run the same command. Pipelines need one round per stage. The cache is keyed by prompt text only, so label runs with `--model`, e.g. `--model manual-sonnet`.

On Windows PowerShell: set the key with `$env:ANTHROPIC_API_KEY="..."` and use `python` instead of `python3`.

## Metrics

| Metric | Meaning |
| --- | --- |
| crux@k | share of cruxes revealed by the first k questions (k = 3, 5, 10) |
| twin@k | share of twins revealed by the first k questions |
| disc@k | crux@k − twin@k; disc@3 and disc@5 are the headline metrics |
| rr | 1 / rank of the first crux-revealing question |
| generic_rate | share of questions the judge marks as fitting any decision |

## Development discipline

- **Dev and test sets.** Every case published so far has been seen while designing pipelines, so it is development data. A frozen test set is kept private: it is run only on frozen versions, and no prompt is changed because of what was seen there.
- **Private cases.** Cases adapted from real accounts, and all their outputs, stay in `cases/private/`, `runs_private/` and `judgments_private/`, which are git-ignored. Judge notes quote hidden facts, so these outputs must not be published either.
- **Leak check.** Before generator prompts go out, no six-word run of any hidden fact may appear in them.

## Known limits

- The interactive null world uses the leaning option as the right answer, which is not always right (see RESULTS.md).
- The judge is a model from the same family as the generator. It agrees with itself (kappa 0.92) and with one human labeller on 40 pairs (kappa 0.67, judge stricter); agreement between people, and with a judge from another model family, is unmeasured.
- 14 to 30 cases give wide confidence intervals; read the CI, not just the mean.

## License

Code: [MIT](LICENSE). Cases in `cases/`: [CC BY 4.0](cases/LICENSE.md).
