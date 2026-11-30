# Writing Crux cases (v1)

A Crux case is a decision frozen at the moment it was made. The question generator sees only what the decider knew. Hidden facts sit behind it: **cruxes**, which make a different option best for the stated goal, and **twins**, which look just as relevant and change nothing.

The v0 pilot taught three things: a plain prompt finds every crux taken from a standard risk checklist; twins like "the vendor changed its logo" are ignored by every system; and with 10 questions there is no room left to rank. v1 cases are written against those three failures.

## The rules

1. **Freeze the moment.** Visible context ends where the decision was made. Nothing learned afterwards leaks into it, not even as a hint.
2. **The visible context leans.** A reader who sees only the visible context should pick `lean_without_hidden`. Every crux favours a different option.
3. **A crux must be learnable in time.** Write `how_to_learn`: whom the decider could have asked, or what they could have checked, before deciding. A fact that only luck or hindsight could reveal is not a crux (judging decisions by outcomes is "resulting"; see Annie Duke).
4. **Prefer cruxes outside the checklist.** Runway, contract clauses, a key person leaving, warranties: a plain prompt asks about all of them. Good cruxes are specific to the situation: what the customer actually measures, which step a process really depends on, a second-order effect of the obvious choice.
5. **Write twins a careful advisor would ask about.** Same topic, same shape, same apparent weight as the crux, and still no effect on the decision given the goal. If nobody would ever ask about the twin, it measures nothing. Explain in `why` why it does not matter.
6. **One twin per crux at least,** linked with `twin_of`.
7. **Goal first.** Cruxes and twins are judged against `goal`. If a twin would matter under a different goal, that is fine; it must not matter under this one.
8. **Famous cases change domain.** Models know Challenger, Everest and *12 Angry Men*. Keep the structure and change the domain, the people and the numbers.
9. **Privacy and provenance.**
   - `human-real`: a real decision, anonymised. Remove names, employers, places and dates that identify anyone.
   - `human-adapted`: a real decision with details changed by a person.
   - `model-adapted`: a public account (a post-mortem, a forum post) adapted by a model.
   - `synthetic`: invented.

   Everything except `synthetic` goes in `cases/private/`, which git ignores. Keep the source link in `notes` only there. The public seed set holds synthetic cases only. Runs and judgments of private cases are written to `runs_private/` and `judgments_private/`, which git also ignores: judge notes quote the hidden facts.
10. **Set `"benchmark": "v1"`** and run `python3 validate_cases.py cases/`. Errors must be fixed; `hint:` lines are worth a second look.

## Difficulty check

A v1 case is kept for the test set only if a plain prompt (B0) and the one-prompt taxonomy (B1) do not both find every crux within their first 5 questions. Cases both find are moved to a `too-easy` list: they still work as smoke tests, but they cannot separate systems.

Run it with `python3 difficulty.py --gen-model <generator label> --judge-model <judge label>` after judging both arms.

This filter makes the set harder for B0 and B1 specifically. Report results with that caveat, and re-check difficulty with any new baseline.

## Headline metrics

`disc@3` and `disc@5`: crux recall minus twin rate within the first 3 and 5 questions. `crux@10` stays as a secondary metric. See `score.py`.

## Template

Copy `cases/TEMPLATE.json`, add `"benchmark": "v1"` and a `how_to_learn` line to each crux.

## Lessons from the test set (2026-11-29)

- **Write for indirection.** If the visible context states a reassurance together with its source (for example, "the onboard computer shows a margin"), checking that source is the obvious first question and the crux is easy. Hard cruxes sit one step further away: the context gives someone's impression, and the crux is a broken or partial source behind it that the context does not name.
- **Say what is right when the cruxes are false.** For interactive Crux, the null world assumes the leaning option is correct when no crux is true. For safety decisions a precautionary option can be right anyway. Until cases have an explicit `null_correct` field, write the visible context so that, without the cruxes, the leaning option is clearly the better one.

## Lessons from test set v2 (2026-11-29)

- **Impressions are not enough either.** Models ask about the source behind "the team lead says…" as readily as about a named source. Indirection inside the frame of the decision does not make a crux hard.
- **Put the crux outside the frame.** The cruxes no arm found are about a topic the visible context does not raise at all and that the way the decision is framed draws attention away from: an institution's survival in a cost comparison, a missing safety device in a question about fatigue, a qualification rule in a question about who does which task. Write the context so that it is complete and convincing on its own terms, and let the crux be about something those terms leave out.

## Lessons from test set v3 (2026-11-29)

- **Outside the frame is not the same as hard to find.** Cruxes written so that the visible context never mentions their topic were still found with the first question in most cases. What made v1 and v2 cruxes hard may have been something narrower than "outside the frame"; we do not know yet.
- **Check crux strength.** A crux must flip the decision on its own. Before freezing, show an independent reader the visible context plus that one crux and confirm they pick the other option. Weak cruxes turn the flip world into a test of how the asker weighs a small cost.
- **Close the escape routes the decider can invent.** If a crux can be neutralised by an obvious follow-up (a workaround, a second source, a promise to fix it), either say in a hidden fact that the escape route does not work or accept that the decider may invent one.

## Strength check before freezing (2026-11-30)

Run `strength_check.py` on every new case and rewrite until all three checks pass:
- **Context alone gives the lean.** A careful reader who sees only the description picks the lean option. If the description already carries warning signs that make the cautious option the sensible default, the flip world can be won without asking. Cases taken from accident reports are especially prone to this: keep the reassurances, drop the hindsight.
- **Every crux flips it on its own,** with confidence 3 or more.
- **Every twin leaves it.** A twin that makes the reader say "unclear" is not a zero-value fact; make it duller.
