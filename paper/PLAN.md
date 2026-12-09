# Paper plan

Status: planning, 2026-12-01. Target: a workshop paper on evaluation methodology, not a full benchmark paper.

## Why not a benchmark paper

Hidden decisive facts, zero-value "twin" controls, an asking agent and a simulated answerer are no longer new on their own. Ask2Decide (Tang et al., arXiv 2611.13015, Nov 2026) hides operator notes in planning and scheduling problems, scores each note by solver-computed regret, includes zero-regret twins, and collects 79 human operator sessions. With 23 frozen private cases, one model family and one human labeller, this project cannot claim a better benchmark. It can claim measured lessons about how such benchmarks go wrong when they are built from natural-language decisions and real incident reports.

The name Crux also collides with CruxBench (Piao et al., NeurIPS 2026), which scores forecasting subquestions by value of information. The benchmark needs a new name before submission; a candidate is **Hinge** (the fact a decision hinges on).

## Working title

*Where the decisive fact hides: three ways hidden-fact benchmarks for decision questions mislead, and checks that catch them*

## Claimed contributions

1. **A two-world protocol for binary natural-language decisions.** Every case is played in a flip world (cruxes true; the right choice changes) and a null world (only twins true; the right choice is the lean). Balanced accuracy rewards finding the crux and penalises unnecessary caution. Ask2Decide has no benign world and does not measure over-caution directly.
2. **Validity threats, each with a check:**
   - *Hindsight leakage.* Cases adapted from incident reports carry the warning signs a careful reader responds to, so the cautious option is right without asking. Check: a reader given only the context must pick the lean.
   - *Rescue invention by the simulated answerer* (candidate, not confirmed). After a crux comes out, an LLM answerer may volunteer workarounds and promises of fixes that neutralise it, a specific form of the over-cooperation reported for LLM user simulators (Zhou et al., arXiv 2603.11245; Shim et al., arXiv 2509.23124). E1 found it in 1 of 65 replayed answers under either prompt, so it is at most a rare effect in these dialogues; the paper reports it as a checked and mostly absent threat.
   - *Weak cruxes.* A crux that does not flip the decision on its own turns the flip world into a test of cost-weighing. Check: a reader given the context plus that crux must pick the other option.
3. **Negative and null results with the protocol:** multi-stage pipelines lose to a plain prompt; prompting the asker to state its lean or look outside the decision's framing shows no reliable gain; placing a crux outside the decision's frame does not make it hard to find.
4. **Knowing the right question is not the same as asking it** (E3 and E4 on v4): the same model lists a crux among its first five questions in 89% of cases but asks any question at all in 24% of conversations; when it does ask, one question finds the crux every time.
5. **A contrast worth testing:** in one-shot question lists, models here separate cruxes from twins sharply (crux@10 85–93%, twin@5 about 4%), while Ask2Decide reports relevant items disclosed only slightly more often than twins. The metrics differ, so this is a hypothesis for discussion, not a finding.

## Theory

The working theory behind the claims, with predictions recorded before E5, is in [THEORY.md](THEORY.md).

## Related work to cover

- Clarification and information seeking: QuestBench (Li, Kim and Wang, arXiv 2503.22674), MediQ (Li et al., arXiv 2406.00922), ElicitBench (Joshi et al., AACL 2026), Ask-before-Plan (Zhang et al., 2024), Collaborative Battleship (Grand et al., 2026), OR-Clarify (Ge et al., 2026), Ask2Decide.
- Value of information: Raiffa and Schlaifer (1961); EVPI question ranking (Rao and Daumé III, 2018); VoI for human–agent communication (Dong et al., arXiv 2601.06407); CruxBench.
- Simulated users: τ-bench (Yao et al.); Sim2Real gap in user simulation (Zhou et al., arXiv 2603.11245); non-collaborative simulators (Shim et al., arXiv 2509.23124).
- Benchmark validity and contamination: hindsight bias (Fischhoff, 1975); incident-report methodology.

Every reference must be read in full before it is cited; the list above comes from search results and abstracts.

## Experiments

| # | Question | Needs | Status |
| --- | --- | --- | --- |
| E1 | How often does the old answerer prompt invent rescues, and does the new rule cut that? Replay the fixed questions from the test-set dialogues under both prompts; a blind checker labels each answer. | Existing transcripts, Claude only | Done: 1 of 65 under each prompt, H-E1 not supported |
| E2 | Does hindsight leak more from incident-report cases? Context check on draft v4 cases before any rewriting, split by source type. | v4 drafts | Done: 11 of 20 vs 3 of 20, p = 0.009, supported |
| E3 | Is the protocol valid once all three checks pass? On frozen v4, does a plain asker beat the never-ask baseline (balanced accuracy 50%)? | Frozen v4 | Done: 62.2%, lower bound 56.8%, supported; i0 asked in 9 of 37 cases |
| E4 | One-shot crux vs twin discrimination on v4. | Frozen v4 | Done: crux@5 89% vs twin@5 35%, supported |
| E5 | Asking styles (i0, i1, i2) and over-caution in the null world. | Frozen v4 | Done (exploratory): i1 and i2 reach 92% flip and 87–92% null against i0's 30% and 95%, as predicted in THEORY.md |
| E6 | Same runs with at least two other model families as asker, and a judge from another family. | API access | Blocked |
| E7 | Judge vs at least two human labellers on a fresh sample. | Two more people | Blocked |

## Open decisions for the author

- API access and a budget for E6. Without it the paper states plainly that every model is from one family.
- Authorship: arXiv and most workshops expect a real name. The project's public handle can stay on the repository.
- Disclosure: most venues require stating how AI tools were used in the research and writing.
- Data release: which v4 cases can be public. Report-derived cases are adapted text; check each source's licence before releasing.
- Venue and deadline: to be checked against current calls for papers; none has been chosen.
