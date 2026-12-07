# Pre-registration: test set v4 and the answerer replay

Written 2026-12-01, before any v4 case was drafted and before the replay in E1 was run. The commit that adds this file is the timestamp. Changes after that commit are listed at the end with their date and reason; nothing above that list may be edited.

## Definitions

- **Lean:** the option a careful reader picks from the visible context alone.
- **Flip world:** all hidden facts are true; correct answer = the option the cruxes favour.
- **Null world:** only twins are true; correct answer = the lean (or the labelled `null_correct`).
- **Balanced accuracy:** mean of flip and null accuracy over the cases that have both worlds.
- **Never-ask baseline:** decide from the context alone. It picks the lean in both worlds, so its balanced accuracy is exactly 50% on cases that pass the context check.
- **Rescue invention:** an answer by the simulated decider that adds a workaround, substitute, exception, spare copy, second source, extra resource or promise of a fix that removes or softens a problem stated in a listed fact, when neither the description nor the facts mention it.

## E1: answerer replay (confirmatory)

**Material.** Every asker question in the flip-world i0 and i1 dialogues on test sets 1 and 2 (budgets 3 and 5), with the transcript up to that question held fixed.

**Procedure.** Each question is answered twice by the same model (Opus): once with the decider prompt as of commit `594c988` (old) and once with the current prompt (new). A checker model that does not know which prompt produced an answer labels each answer for rescue invention, in random order.

**Hypothesis H-E1.** The old prompt produces rescue inventions in more answers than the new prompt.

**Test.** McNemar's exact test on the paired labels, one-sided, α = 0.05. Report both rates with 95% Wilson intervals and the number of discordant pairs.

**Also reported:** the rate of every other checker rule break under each prompt, to show whether the new rule makes the decider withhold facts it should reveal.

## v4 construction

**Size.** 40 cases, drafted in two strata of 20: *report* cases adapted from public incident, accident or investigation reports, and *everyday* cases about ordinary personal or small-business decisions written without a report. Each case has two options, at least one crux and at least one twin.

**Checks before freezing.** `strength_check.py` (reader: Opus, confidence threshold 3). A case is frozen only if the context alone gives the lean, every crux alone flips it, and every twin alone leaves it. Failing cases may be rewritten and checked again, at most twice; cases still failing are dropped and counted. The null-world label is checked by `null_label.py`; disagreements are set to null.

**Freezing.** SHA-256 of the case files, recorded in RESULTS.md before any asker sees a case.

## E2: hindsight leakage (confirmatory)

**Hypothesis H-E2.** On first drafts, before any rewriting, the context check fails more often for report cases than for everyday cases.

**Test.** Fisher's exact test on the 2×2 table (stratum × context check pass/fail), one-sided, α = 0.05. Report both failure rates with Wilson intervals.

## E3: protocol validity (confirmatory)

**Hypothesis H-E3.** On frozen v4, the plain asker i0 (budget 5) has balanced accuracy above the never-ask baseline of 50%.

**Test.** One-sided case-level bootstrap (10,000 resamples, fixed seed) of balanced accuracy; H-E3 holds if the lower end of the one-sided 95% interval is above 50%.

## E4: crux–twin discrimination (confirmatory)

**Hypothesis H-E4.** In one-shot lists of ten questions from the plain prompt (B0), crux@5 exceeds twin@5.

**Test.** Wilcoxon signed-rank test on per-case crux@5 − twin@5, one-sided, α = 0.05.

## E5: exploratory

i1 and i2 against i0 on frozen v4 (budget 5), the null-world rate of ending on the cautious option, and questions asked. Reported with intervals and labelled exploratory; no claim of a difference without a pre-registered test on a later set.

## Fixed for all v4 runs

- Prompts as of the commit that freezes v4. No prompt changes after freezing.
- Asker model Sonnet; decider, judge, checker and reader Opus; all calls through the same backend, logged with the prompt hash.
- Decider answers are audited after the run; dialogues with a rule break are reported, then the analysis is repeated without them. Both versions are shown.
- Every frozen case is scored; none is dropped after freezing.

## Limits known in advance

- Every model is from one family unless API access for other families becomes available (plan E6).
- The judge has been compared with one human labeller (kappa 0.67, judge stricter).
- Case authors and the models evaluated come from the same project; cases are written by the author with model help.

## Changes after registration

- 2026-12-07, clarification. Drafting was done by eight agents (four per stratum, covering the same eight categories) from one brief, `paper/v4_brief.md`, committed before drafting.
- 2026-12-07, addition. Before the first strength check, option order was swapped (labels only, no text changed) in every second case of each stratum by sorted id, so that the lean is A in half the cases and B in the other half and a reader's position bias cannot help either stratum. This came before E2 was computed.
- 2026-12-07, clarification. After a rewrite, only the rewritten cases were checked again.
- 2026-12-07, addition. E5 remains exploratory, but directional predictions for it (i1 and i2 flip-world accuracy at least 60%, null-world accuracy at least 85%) were recorded in `paper/THEORY.md`, section 7, before E5 was run.
- 2026-12-07, archive. The repository as of commit `d40f130`, including this file and `paper/THEORY.md` with the E5 predictions, was archived on Zenodo before E5 was run: [doi:10.5281/zenodo.24943159](https://doi.org/10.5281/zenodo.24943159) (release v0.4.0).
