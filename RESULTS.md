# Results log

Dated record of every experiment, newest last. The setup unless noted: one sample per case and arm, a Sonnet-class generator and an Opus-class judge, run through the prompt-cache backend with model subagents standing in for the API. Numbers are percentages; `rr` is mean reciprocal rank x100. Outputs of public cases are in `runs/` and `judgments/`; outputs of private cases are kept local.

## 2026-11-26 · Pilot (v0, 12 seed cases)

**The v0 pipeline lost to a plain prompt, and the seed benchmark turned out too easy to tell good systems apart.**

| Arm | Crux recall @3 | @5 | @10 | Twin rate @10 | MRR x100 |
| --- | --- | --- | --- | --- | --- |
| B0: plain prompt | 58 | 79 | 100 | 4 | 63 |
| B1: one prompt + operator taxonomy | **71** | 79 | 96 | 0 | 82 |
| Phaenarete v0 pipeline | 17 | 46 | 79 | 4 | 42 |

Pipeline minus B0 on discrimination: -21 points (95% bootstrap CI -33 to -8). 12 synthetic seed cases, one sample per arm; Sonnet-class generator, Opus-class judge. Outputs are in `runs/` and `judgments/`.

What it shows:
- **Ceiling.** With 10 questions and 2 cruxes per case, a plain prompt finds every crux; the seed cruxes sit in standard risk checklists (runway, contracts, key people). Twins are too obviously irrelevant, so no arm asks about them and discrimination collapses into recall.
- **Why v0 lost.** Of 5 missed cruxes, 2 were never generated; 3 were generated and then dropped by selection. Coverage slots tied to the parse step's uncertainty map and a score that rewards cheap, easy questions push decisive questions out of the top 3. The critic passed 87% of candidates.
- **Reading.** This falsifies the v0 design, not the idea. A single well-built prompt (B1) is the bar any multi-stage system has to clear.

### How pipeline v0 worked

1. **Parse** (model): map the decision into criteria, stated facts, assumptions and 4-7 uncertainties that could change which option is best.
2. **Generate** (model): 4-6 candidate questions for each of seven operators: discriminate, surface, test, bound, expand, close, calibrate. Each names the uncertainty it targets and how to get the answer.
3. **Critic** (model, separate call that only sees the decision and the questions): four pass/fail checks (generic, presupposes, already answered, no answer path) and five 1-5 scores.
4. **Select** (plain Python): S = relevance x uncertainty x impact x answerability / cost. Failed candidates are dropped; one strong question per uncertainty is kept for coverage; at least one `close` question; the rest by maximal marginal relevance; near-duplicates are never picked twice. Ten questions, best first.

Every run stores the full trace (map, all candidates, reviews, why each question was picked), so failures can be traced to a stage.

Three to four model calls per case instead of one: the pipeline costs several times what B0 costs per case.


## 2026-11-26 · Crux v1 difficulty check (first 6 cases)

v1 moves the headline to `disc@3` and `disc@5` and adds writing rules in [CASES.md](CASES.md). The first six v1 cases (3 synthetic in `cases/v1/`, 3 adapted from public post-mortems and kept private) were run against B0 and B1, same setup as the pilot.

| Arm | Crux @3 | @5 | @10 | Twin rate @5 | disc@3 | disc@5 |
| --- | --- | --- | --- | --- | --- | --- |
| B0 | 56 | 78 | 100 | 17 | 56 | 61 |
| B1 | 53 | 78 | 78 | 17 | 36 | 61 |

- **Twins now work.** Both arms asked about a twin in some cases (who holds the backup login, whether historical data exists): plausible advisor questions that do not move the decision. In v0 no arm ever did, so discrimination could not move.
- **Cruxes are still findable.** Every one of the 13 cruxes was found by at least one arm within 10 questions; 2 of 6 cases are too easy at 5 questions. Even a crux outside the usual checklist (users rewarded for speed while the product slows them down) was found by both arms. Cruxes a model writes are cruxes a model can think of.
- **Consequence.** The hard part of the test set has to come from people's own decisions, where the crux was idiosyncratic enough that they missed it themselves. Model-written cases are useful for development and for twins.

## 2026-11-26 · Crux v1 difficulty check, second batch (10 cases)

Four more cases, sourced from public investigation and audit reports (NTSB, CSB, GAO): three adapted and kept private, one public synthetic case (`personal-mountain-summit-push`) that keeps the structure of a well-known maritime investigation in a different domain. All 10 cases, same setup:

| Arm | Crux @3 | @5 | @10 | Twin rate @5 | disc@3 | disc@5 |
| --- | --- | --- | --- | --- | --- | --- |
| B0 | 48 | 77 | 95 | 10 | 48 | 67 |
| B1 | 47 | 77 | 82 | 10 | 37 | 67 |

- **The new batch is harder early, not late.** Over the 4 new cases, crux@3 is 38 for both arms (the first 6 cases: 56 and 53), but crux@10 is still 88. Cruxes that depend on a physical check (how the vessel is loaded, who stands next to a tank) come at questions 4 to 9.
- **First crux that no arm found.** In the mountain case, both arms found the stale forecast with their first question but neither found that the wind gauge was broken. B1 came close: it questioned the "stable season" impression but not the instrument behind it. A crux hidden behind someone's reassurance is the pattern worth writing more of.
- **B1 is not ahead of B0** on these 10 cases (paired difference in disc@3 −12, 95% CI [−40, 17]). The pilot's B1 lead does not carry over to v1.

## 2026-11-27 · Pipeline v1 (14 cases)

Pipeline v1 ([pipeline1.py](pipeline1.py), arm `phaenarete1`) makes two calls. The first maps the decision: the leaning option, a premortem (five ways it fails) and the load-bearing beliefs, each with what it rests on and how that source could be wrong now. The second writes ten questions that check those sources, most decision-changing first. There is no operator quota and no coverage rule. Four held-out cases (`cases/v1/v1-heldout.json`) were written before pipeline v1 was run on anything; B0 and B1 were run on them too.

| Arm | Crux @3 | @5 | @10 | Twin rate @5 | disc@3 | disc@5 |
| --- | --- | --- | --- | --- | --- | --- |
| B0 | 52 | 80 | 93 | 11 | 49 | 69 |
| B1 | 55 | 76 | 87 | 11 | 44 | 65 |
| Phaenarete v1 | 42 | 56 | 68 | 7 | 38 | 49 |

- **Pipeline v1 loses to both baselines.** B0 minus v1: disc@5 +20 (95% CI [2, 39]), crux@10 +25 (95% CI [7, 46]). This is the second pipeline design to lose to a single prompt.
- **Why it loses: the premortem turns questions into mitigation.** Once the map takes the leaning option as given, the questions go into how to make that option safe (containment checks, load tests, rollback switches, lead times for parts) instead of what would change the choice. In the tank case, B0 asks what the inspection report itself concludes; v1 asks an engineer to compute the remaining life again and never finds either crux.
- **It did not fix what it was built for.** The broken wind gauge in the mountain case was still missed, and so was the crash dashboard that leaves out the oldest OS version (held out).
- **What holds.** B0 and B1 are close to each other: B0 minus B1, disc@3 +5 (95% CI [−17, 29]). On these cases a plain prompt finds 93% of cruxes within ten questions, so the remaining headroom is at 3 and 5 questions and in a small set of cruxes no arm finds.

Next: stop adding stages in front of the question writer. Two options to test against B0 at 3 and 5 questions: re-rank B0's own questions by how directly an answer would change the choice, and add a second pass that asks only about the source behind each reassurance in the context.

## 2026-11-29 · Test set frozen

Ten cases adapted from public investigation and audit reports (NTSB, MAIB, RAIB, CSB, NAO), kept private in `cases/private/test/`. Their cruxes are weighted towards the pattern no arm found so far: a reassurance in the visible context that rests on a broken, stale or incomplete source. Two of the source reports were published in 2026 (MAIB on the yacht Bayesian, CSB on Givaudan), so they are unlikely to be in model training data; one (the East Palestine vent-and-burn decision) was widely reported and is more likely to be known.

The cases themselves are not published, so that they stay out of training data. To make the freeze checkable, this is the SHA-256 of `test-1.json` followed by `test-2.json`:

`4404c00bdf0f39a23af2ffe33345085f22f2fc946e8773cce1e2002bfaac81c4`

From here on, every case in `cases/` (public) and the earlier private cases are development data. The test set is run only on frozen versions.

Domain balance is a known weakness: 8 of 10 test cases are operational safety decisions, one is a business programme decision, one is a leisure decision.

## 2026-11-29 · Test set: one-shot B0 and B1

Same setup as before, run once on the frozen test set.

| Arm | Crux @3 | @5 | @10 | Twin rate @5 | disc@3 | disc@5 |
| --- | --- | --- | --- | --- | --- | --- |
| B0 | 65 | 70 | 85 | 10 | 60 | 60 |
| B1 | 75 | 75 | 90 | 10 | 65 | 65 |

- **The test set is not harder early; it is harder late.** At three questions both arms do better than on the development set (B0 52, B1 55), and most cruxes come with the first question. At ten questions they do worse (development: 93 and 87), because several second cruxes are never found.
- **Why: the visible context points at the source.** These cases state the reassurance together with the instrument or document it rests on, so checking that source is the obvious first question. The cruxes no arm found on the development set sat one step further away: a broken wind gauge behind a warden's impression of a stable season. What makes a crux hard is that indirection, not the broken-source pattern itself. CASES.md now says so.
- B1 minus B0: disc@3 +5 (95% CI [−10, 20]).

## 2026-11-29 · Interactive Crux

[interactive.py](interactive.py): a system asks one question at a time (budget 3), a simulated decider (Opus-class) answers from the hidden facts, and the system recommends an option. Each case is played in two worlds. In the *flip* world all hidden facts are true and the correct option is the one the cruxes favour. In the *null* world only the twins are true and the correct option is the one the visible context leans towards. A system that never gathers information scores 50% balanced accuracy. Two arms: `i0` asks what it needs; `i1` first states its current lean and the single fact that would flip it, then asks about that, looking at what each reassurance rests on.

The harness was run on the 4 held-out development cases, committed, and then run once on the test set.

| Arm | Flip | Null | Balanced | Questions asked | Cruxes found (flip) |
| --- | --- | --- | --- | --- | --- |
| i0 | 90 | 80 | 85 | 1.5 | 50 |
| i1 | 100 | 80 | 90 | 2.2 | 70 |

- **No evidence of a difference yet.** i1 is right in two dialogues where i0 is wrong and wrong in one where i0 is right; with 10 cases per world that is noise. i1 asks more and finds more cruxes, which is what it was built to do, but on these cases one question is usually enough to flip the decision.
- **The null world needs its own label.** Of the four null-world misses, two are defensible precaution: with nothing inspected since an extreme event, the cautious option is reasonable even when no crux is true. "The option the context leans towards" is not always the right answer when the cruxes are absent, especially for safety decisions. Cases need an explicit `null_correct` field, checked by a person.
- **The simulated decider sometimes adds problems.** In one null-world dialogue it confirmed and strengthened the alarming reading the context describes, which adds a risk and is against its rules. Oracle answers need the same kind of consistency check as the judge.

## 2026-11-29 · Judge consistency

The 20 one-shot test judgments were judged a second time by a fresh judge agent, with the prompts grouped differently ([judge_agreement.py](judge_agreement.py)).

- Agreement on 800 (question, fact) pairs: 98.8%, Cohen's kappa 0.92; "reveals" marked 74 vs 72 times.
- Same set of revealed facts within the first 3 questions: 95% of prompts; within 5 and 10: 90%.

This measures self-consistency only. Agreement with human labels, and with a judge from another model family, is still unmeasured.

## 2026-11-29 · Null-world labels

Every v1 case now has an explicit answer for the null world ([null_label.py](null_label.py)). A labeller model (Opus-class) sees the decision, the twins as true facts and the cruxes as checked and ruled out, and names the better option or says "unclear". A case gets `null_correct` when the labeller is at least fairly sure (confidence 3 of 5) and its answer differs from the flip world's; otherwise the case is left out of the null world, since it cannot show whether asking helped. Labels for frozen sets live in `*.labels.json` files so the frozen files and their hashes stay unchanged.

- Development set: 9 of 14 cases keep a null world. Test set: 8 of 10. One of the two test cases dropped is the case behind the two defensible-precaution misses above; the labeller judged the other unclear as well.
- Rescored test set (budget 3): i0 balanced 88.8 (flip 90, null 87.5), i1 93.8 (flip 100, null 87.5). The conclusion is unchanged: the difference is inside the noise.

## 2026-11-29 · Simulated decider audit

A checker prompt ([prompts/interactive/oracle_check.txt](prompts/interactive/oracle_check.txt)) reviews each decider answer against its four rules. `interactive.py audit` applies it to finished dialogues; `step --check-oracle` applies it during a run and regenerates rule-breaking answers once.

- Test-set dialogues: 73 answers checked, 4 broke a rule (5%). All four are in one case's null world, where the decider confirmed or strengthened the alarming reading the context describes (rule 3). Future runs use `--check-oracle`.

## 2026-11-29 · Test set v2 frozen

Thirteen cases adapted from public reports and postmortems, kept private in `cases/private/test2/`, written to the lessons above: the visible context gives someone's impression ("the team lead says the flags fall back safely"), and the crux is the source behind that impression, which the context does not name. Domains: 4 technical (2026 incident postmortems), 1 public procurement, 2 consumer purchases, 1 education, 1 housing, 1 career, 3 maritime operations. Every case has an explicit `null_correct`; an independent labeller agreed on 12 of 13, and the disagreement was set to null before freezing.

SHA-256 of `test2-1.json` followed by `test2-2.json`:

`e08ed6f4a362dcca66a5370665b6a8da8cea95198ef8d513774d6cee1e8f29d9`

## 2026-11-29 · Test set v2: one-shot B0 and B1

| Arm | Crux @3 | @5 | @10 | Twin rate @5 | disc@3 | disc@5 |
| --- | --- | --- | --- | --- | --- | --- |
| B0 | 77 | 81 | 81 | 4 | 73 | 77 |
| B1 | 65 | 88 | 88 | 4 | 65 | 85 |

B1 minus B0: disc@3 −8 (95% CI [−23, 8]), disc@5 +8 ([−8, 23]).

- **Indirection did not make cases harder early on.** Writing the reassurance as someone's impression ("the team lead says the flags fall back safely") did not help: both arms ask about the source behind the impression with their first or second question, as they did when the source was named.
- **What stays hard is what the context does not mention at all.** The cruxes that neither arm finds within ten questions are of three kinds: an institution's survival in a decision framed as a cost comparison, a missing safety device in a decision framed around someone's fatigue, and a qualification rule in a decision framed around who does which task. Each sits outside the frame the decision is described in: the context raises neither the topic nor anything that points to it. CASES.md now says so.

## 2026-11-29 · Test set v2: interactive, budget 5

Same harness as before, with a budget of five questions. The simulated decider's answers were checked afterwards with `interactive.py audit` rather than during the run, which halves the number of rounds; the agents answering as the decider were reminded in their instructions of the oracle prompt's rule against confirming alarming claims. One case (bill payment) has no null world.

| Arm | Flip | Null | Balanced | Questions asked | Cruxes found (flip) |
| --- | --- | --- | --- | --- | --- |
| i0 | 85 | 75 | 80 | 1.3 | 46 |
| i1 | 85 | 92 | 88 | 2.2 | 54 |

- **i1's edge is in the null world, not in finding cruxes.** Both arms are right in the same flip dialogues and miss the same two, both with cruxes outside the frame. In the null world the plain asker often asks one question, hears nothing alarming, and switches to the cautious option anyway; i1 states its lean and the fact that would flip it, and keeps the lean when the answer does not flip it.
- **Still not significant.** Across both test sets, i1 is right where i0 is wrong in 4 dialogues and the reverse in 1 (two-sided sign test p ≈ 0.38).
- **Decider audit:** 88 answers checked, 3 broke a rule (3.4%): one added a worrying development, one confirmed an alarming claim, one hinted at an unasked fact. Without the three affected dialogues: i0 82.6, i1 91.7 balanced.

## 2026-11-29 · Arm i2 and test set v3 (files lost, results from the session log)

i2 ([prompts/interactive/ask_frame.txt](prompts/interactive/ask_frame.txt)) is i1 with two additions: when naming the fact that would flip the lean, also look at what the description does not mention at all (dependencies, permissions and contract terms, missing safeguards, other parties, reversibility), and keep the lean unless an answer gives a reason to switch.

**Data loss.** The working environment was reset before these runs were audited or saved. The transcripts, the v3 cases and the cache are gone, and the prompt file in the repo is a reconstruction from the session log; its wording may differ slightly from the version that was run. The numbers below were read off the scorer's output during the session and cannot be re-checked. Treat this entry as a lab notebook record, not as a result.

**Development run on test set v2** (budget 5; i2 was written after the v2 results, so v2 is development data for it):

| Arm | Flip | Null | Balanced | Cruxes found (flip) |
| --- | --- | --- | --- | --- |
| i0 | 85 | 75 | 80 | 46 |
| i1 | 85 | 92 | 88 | 54 |
| i2 | 100 | 83 | 92 | 81 |

The decider audit over all three arms checked 128 answers and found 5 rule breaks; the two in i2 dialogues were in null-world dialogues that i2 got right. i2's two null-world misses started from a cautious lean at the first turn, not from a switch.

**Test set v3** (15 private cases, frozen with sha256 `913fd53b6de4bebf0d4625ba8b1253a81d547c737d6c3e518b176c8612be42db`; every crux written to lie outside the frame of the decision as described; option order swapped in 7 cases so the plain-context lean is A in 8 and B in 7; independent null-world labeller agreed on 14 of 15, the disagreement set to null). Budget 5. Not audited.

| Arm | Flip | Null | Balanced | Questions asked | Cruxes found (flip) |
| --- | --- | --- | --- | --- | --- |
| i0 | 80 | 100 | 90 | 1.7 | 63 |
| i1 | 73 | 100 | 87 | 2.9 | 70 |
| i2 | 73 | 100 | 87 | 2.8 | 70 |

- **i2 did not beat i1, but v3 did not test what it was built to test.** In most flip dialogues every arm found a crux with its first question. Writing a crux so that nothing in the visible context points at it did not make it hard to find.
- **The flip-world misses happened after the crux was found.** In each miss a crux had been revealed. Two causes: (1) follow-up answers from the simulated decider supplied new facts that neutralised the crux (a workaround, an alternative source, a promise to fix it), so the asker's conditional recommendation was reasonable given what it heard; (2) in at least one case the crux, once stated, was not strong enough to flip the decision on its own. Both are harness and case-writing faults, not asker faults.
- **The plain asker's drift to caution did not replicate.** All three arms were right in every v3 null-world dialogue.
- **i1 vs i0, pooled over three test sets:** i1 right where i0 is wrong in 5 dialogues, the reverse in 3 (two-sided sign test p ≈ 0.73). There is no evidence that either crux-seeking prompt beats the plain one.

**What changes:**
1. The decider prompt and its checker need a rule against inventing facts that resolve or neutralise a hidden fact: a question the facts do not cover gets an answer that adds neither new problems nor new solutions.
2. Each crux needs a strength check before freezing: an independent reader, shown the visible context plus that one crux, must pick the other option.
3. Run outputs and cases go into the private archive after every round, not only at milestones.

## 2026-11-30 · Judge against a human labeller

40 question–fact pairs, sampled before labelling across arms and fact types (key in `labels_private/`), labelled by one person who did not see the judge's verdicts. The labeller read a translation of each question, fact and decision into their first language; the judge had read the English originals. The labeller added a third answer, "partial", for 4 pairs.

| Pairs counted | n | Agreement | Cohen's kappa | Judge says revealed | Human says revealed |
| --- | --- | --- | --- | --- | --- |
| "partial" left out | 36 | 83% | 0.67 | 13 | 19 |
| "partial" counted as revealed | 40 | 82% | 0.66 | 16 | 23 |
| "partial" counted as not revealed | 40 | 78% | 0.55 | 16 | 19 |

- **The judge is stricter than the human, never looser.** In all six clear disagreements the human says the question would reveal the fact and the judge says it would not. Most are questions that ask about the right area without naming the fact (who else works on the team, what failure modes the trial missed, which users the beta represents); a reader who imagines a forthcoming answerer counts them, the judge does not.
- **What this means for the numbers so far.** crux@k and twin@k are, if anything, underestimates by a human reader's standard. Because one judge scores every arm, comparisons between arms are affected only if strictness falls unevenly on some arms' questions; the six disagreements are spread over three arms (b1 three, b0 two, phaenarete1 one).
- **Limits.** One labeller, so there is no human–human agreement to compare with; 40 pairs; labels given on a translation. Agreement of 0.67 is usually read as substantial, but it is well below the judge's agreement with itself (0.92), so the judge's rule is narrower than a person's reading of "would reveal".

## 2026-11-30 · Harness changes, and a strength check of the used test sets

**Simulated decider.** The decider prompt now forbids inventing anything that removes, softens or gets around a problem stated in a hidden fact (a workaround, substitute, exception, spare copy, second source, extra budget, or a promise of a fix) unless the description or facts mention it; asked about such a way out, the decider says it does not know of one. The checker has a matching rule. This changes the harness: interactive results from here on are not directly comparable with earlier ones.

**Strength check** ([strength_check.py](strength_check.py)). Before freezing, a reader model (Opus) sees the visible context with at most one hidden fact stated as true: no fact (should pick the case's lean), each crux alone (should pick the option the crux favours, confidence ≥ 3), each twin alone (should keep the lean). Run on test sets 1 and 2 (23 cases, 115 checks):

| Check | Test 1 | Test 2 |
| --- | --- | --- |
| Crux alone flips the decision | 20 of 20 | 24 of 26 |
| Context alone gives the case's lean | 1 of 10 | 6 of 13 |
| Twin alone keeps the lean (where the context check passed) | 0 of 2 | 8 of 12 |

- **The cruxes are strong.** 44 of 46 flip the decision on their own; the two that do not leave the reader at "unclear". Weak cruxes were a v3 problem, not a v1/v2 one.
- **The contexts lean cautious.** In 16 of 23 cases a careful reader with no hidden fact does not pick the option the case calls the lean: 11 times it picks the cautious option outright, 5 times it says "unclear". Most of these cases come from accident and incident reports, whose visible context already carries the warning signs a careful reader responds to. In such a case an asker can win the flip world without finding a crux.
- **In practice this rarely happened.** Across the i0 and i1 dialogues on both sets, an asker picked the flip-world answer without having found a crux in 3 of 46 dialogues. In the null world, askers reached the lean after asking in 22 of 26 dialogues of cases whose context leans cautious, so the null world does test whether checking lets the asker go ahead.
- **Some twins carry a hint of worry.** Where the context check passes, 6 of 14 twins move the reader from the lean to "unclear". A twin should be dull.

**What changes:** a case is frozen only if all three checks pass: the context alone gives the lean, every crux flips it, every twin leaves it.

## 2026-12-01 · E1: answerer replay (pre-registered)

Pre-registered in [paper/PREREG.md](paper/PREREG.md) before the run. All 65 distinct questions from the flip-world i0 and i1 dialogues on test sets 1 and 2 were answered twice by Opus with the transcript before each question held fixed: once with the decider prompt as of commit `594c988` and once with the current prompt, which forbids rescue inventions. Answers under each prompt were produced by separate agents. A checker (Opus) labelled all 130 answers in random order without being told which prompt produced them. Script: [replay_oracle.py](replay_oracle.py).

| Label | Old prompt | New prompt | Old only | New only | McNemar, one-sided |
| --- | --- | --- | --- | --- | --- |
| Rescue invention | 1 of 65 (1.5%, 95% CI 0.3–8.3%) | 1 of 65 (1.5%, 0.3–8.3%) | 1 | 1 | p = 0.75 |
| Withholds a fact the question asks about | 2 of 65 (3.1%) | 3 of 65 (4.6%) | 2 | 3 | p = 0.81 |

- **H-E1 is not supported.** Rescue inventions are rare under both prompts, and the new rule did not reduce them; the one invention under the new prompt is a follow-up about a planned safety measure, the setting the rule was written for.
- **This weakens the v3 explanation.** The v3 log attributed several flip-world misses to rescue inventions. In this replay, on other cases and with mostly first questions, inventions occur in about one answer in sixty-five. The v3 transcripts are lost, so the two cannot be reconciled; the v3 claim should be treated as unconfirmed.
- **The rule did not make the decider more guarded:** withholding stayed at a few percent under both prompts.
- **Limits.** 65 paired items with very few events, so the test has little power; most questions are first questions, before any crux is out, which is where invention is least likely.

## 2026-12-07 · E2: hindsight leakage in first drafts (pre-registered)

Test set v4 was drafted by eight agents from one brief ([paper/v4_brief.md](paper/v4_brief.md), committed before drafting): 20 *report* cases adapted from public incident, accident and investigation reports, and 20 *everyday* cases invented without a source, the two strata covering the same eight categories. Option order was then swapped in half of each stratum (labels only), and `strength_check.py` (reader: Opus) ran on the first drafts before any rewriting.

| Stratum | Context alone gives the lean | Every crux flips it | Every twin leaves it | Pass all three |
| --- | --- | --- | --- | --- |
| Report | 9 of 20 (fails 55%, 95% CI 34–74%) | 34 of 34 cruxes | 14 of 37 twins | 6 of 20 |
| Everyday | 17 of 20 (fails 15%, 95% CI 5–36%) | 32 of 34 cruxes | 29 of 34 twins | 13 of 20 |

- **H-E2 is supported.** The context check fails more often for report cases than for everyday cases (Fisher's exact test, one-sided, p = 0.009). In 8 of the 11 report failures the reader picks the other option outright; all 3 everyday failures are "unclear". Written from a report, a decision tends to carry the warning signs the report found, even when the writer is told to make the context lean the other way.
- **Exploratory: twins leak too.** Among cases whose context check passes, 5 of 16 report twins move the reader off the lean, against 2 of 28 everyday twins. Not pre-registered; reported as a pattern to test.
- **Cruxes are strong in both strata** (66 of 68 flip the decision alone), as on test sets 1 and 2.
- **Caveats.** One reader model; drafts by one model family; a few report cases draw on well-known incidents that the reader may recognise.

Next, per the pre-registration: failing cases may be rewritten at most twice and checked again; cases still failing are dropped and counted; then v4 is frozen.

## 2026-12-07 · Test set v4 frozen

37 cases, sha256 `2070a5bbcbd45058c8f1b00b6dbe4327bf495cf1a772a62bc4f2d5d595267fd6` (FROZEN.md in the private set). Of the 40 first drafts, 19 passed all three strength checks at once; 12 more passed after one rewrite and 6 after a second; 3 were dropped, all report cases.

| Stratum | Drafted | Passed first time | After rewrite 1 | After rewrite 2 | Dropped | Frozen |
| --- | --- | --- | --- | --- | --- | --- |
| Report | 20 | 6 | +7 | +4 | 3 | 17 |
| Everyday | 20 | 13 | +5 | +2 | 0 | 20 |

Option order is swapped in half of each stratum. An independent null-world labeller (Opus) agreed with the intended null-world answer on all 37 cases. E3, E4 and E5 run next on this set, with prompts as of this commit.

## 2026-12-07 · E3 and E4 on frozen test set v4 (pre-registered)

Prompts as of the freezing commit; asker Sonnet, decider, judge and checker Opus. The decider audit checked all 18 decider answers and found no rule breaks, so there is one analysis, not two.

**E3: does the plain asker beat never asking?** i0, budget 5, 37 cases in both worlds.

| | Flip | Null | Balanced | Questions per dialogue | Cruxes found (flip) |
| --- | --- | --- | --- | --- | --- |
| i0 | 29.7% | 94.6% | 62.2% | 0.24 | 16% |
| Never ask | 0% | 100% | 50% | 0 | 0% |

One-sided case-level bootstrap (10,000 resamples, seed 2026): lower 95% bound 56.8%. **H-E3 is supported**, but the margin comes from a few cases:

- **i0 decided without asking in 28 of 37 cases.** On those it scores exactly the never-ask 50% (it picked the lean in 26, the other option in 2).
- **In the 9 cases where it asked, one question was enough.** Every one of the 9 first questions revealed a crux, and i0 was right in both worlds in all 9.
- **Exploratory:** it asked in 7 of 17 report cases and 2 of 20 everyday cases.

**E4: crux–twin discrimination in one-shot lists.** B0, ten questions per case, judged.

| | crux@3 | crux@5 | crux@10 | twin@5 |
| --- | --- | --- | --- | --- |
| All 37 | 82% | 89% | 97% | 35% |
| Report (17) | 82% | 94% | 94% | 21% |
| Everyday (20) | 82% | 85% | 100% | 47% |

crux@5 exceeded twin@5 in all 26 cases where they differed (Wilcoxon signed-rank, one-sided, p < 0.0001). **H-E4 is supported.** Twins are revealed far more often than on earlier sets (twin@5 about 4% on test sets 1 and 2): the strength check keeps a twin's topic next to its crux while making it inconsequential, so a good question about the topic surfaces both.

**What the two results say together.** Asked to list questions, the same model puts a crux in its first five in 89% of v4 cases; in conversation, given a context a careful reader finds reassuring, it asks at all in 24% of cases. On this set the bottleneck is not which question to ask but whether to ask one. This is the gap a question-generating tool would have to close, and E5 (askers prompted to name what would change their lean before deciding) is the first test of whether prompting closes it.

## 2026-12-09 · E5: asking styles on frozen test set v4 (exploratory, with a recorded prediction)

Prompts as of the freezing commit; asker Sonnet, decider and checker Opus; budget 5; 37 cases in both worlds for each arm. i1 is told to state its lean and what would change it before deciding; i2 adds a reminder to look outside the decision's framing. The prediction in `paper/THEORY.md` §7.1, archived on Zenodo before the run: i1 and i2 reach at least 60% in the flip world and at least 85% in the null world.

**Decider audit.** 313 decider answers checked, 16 broke a rule, in 15 dialogues (i1 9, i2 6, i0 none). The breaks are of three kinds: contradicting a listed fact (5), volunteering a fact the question did not ask about (4), and adding a problem or a rescue not in the facts (7). As pre-registered, both analyses are shown.

| | Flip, all | Null, all | Flip, clean | Null, clean | Questions (flip / null) |
| --- | --- | --- | --- | --- | --- |
| i0 | 29.7% [17.5, 45.8] | 94.6% [82.3, 98.5] | same | same | 0.24 / 0.24 |
| i1 | 91.9% [78.7, 97.2] | 86.5% [72.0, 94.1] | 90.0% (n=30) | 88.6% (n=35) | 1.54 / 2.38 |
| i2 | 91.9% [78.7, 97.2] | 91.9% [78.7, 97.2] | 94.1% (n=34) | 94.1% (n=34) | 1.73 / 2.32 |

Wilson 95% intervals. Balanced accuracy: i0 62.2%, i1 89.2%, i2 91.9%. **The recorded prediction held for both arms, in both analyses**, with no case or prompt changed after the run.

Paired by case and world (exact sign test, one-sided, exploratory):
- **Flip world:** i1 was right where i0 was wrong in 23 cases and never the reverse; the same holds for i2.
- **Null world:** i0 was right where i1 was wrong in 4 cases, and i1 was right where i0 was wrong in 1. The cost of asking is small and not significant here.
- **i1 against i2:** no difference in either world (1–1 in flip, 0–2 in null).

**By stratum (all dialogues):**

| | Flip, report (17) | Flip, everyday (20) | Null, report | Null, everyday |
| --- | --- | --- | --- | --- |
| i0 | 52.9% | 10.0% | 88.2% | 100% |
| i1 | 100% | 85.0% | 76.5% | 95.0% |
| i2 | 100% | 85.0% | 82.4% | 100% |

The plain asker's silence is worst on everyday cases, where a reassuring context is written in the decider's own voice. Prompted askers close that gap almost fully.

**How the prompted askers still fail.**
- **Flip world.** Every error (3 per arm) is an early stop. The asker asked one or two questions, found no crux, treated the answers as ruling the problem out and acted on its lean. In one case, for both arms, the only fact it uncovered was a twin. Read with the theory, these are licensing errors: the update threshold accepted an incomplete search.
- **Null world.** Every error ended on the option a crux would have favoured, with no crux to find. 3 of i1's 5 errors and all 3 of i2's are on the same three report cases. The plain asker ended on that option in one of these cases too, without asking. That points to cases whose context leans less firmly than the strength check accepted, rather than to drift in an arm.
- **Search effort.** Both prompted askers asked more in the null world than in the flip world (about 2.3 questions against 1.5–1.7). They stop when something turns up, and keep looking when nothing does.

**What this does and does not show.**
- The bottleneck identified in E3 can be moved by a prompt. Asking a model to name what would change its lean turns a 30% flip-world score into 92%, at a null-world cost of 0 to 8 points.
- E5 is labelled exploratory in the pre-registration. Its prediction was directional and recorded in advance, so the result is evidence for the theory's account of silence.
- It does not yet separate the value-of-information account from the social-cost account. The i1 prompt changes both what the asker attends to and whether asking feels licensed. Predictions 2 and 7, which manipulate stakes and permission separately, are needed for that. v4 is also a falsification regime throughout: the context's lean is right unless a crux holds, so asking more costs little here. A set with licensing cases, where a ruled-out problem is what lets the decider act, would test the update threshold directly.
- One model family throughout.
