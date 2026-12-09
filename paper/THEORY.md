# Theory: when a question decides a decision

Written 2026-12-07, after E1–E4 and before E5. Section 7 lists predictions, the first of which E5 tests; they are recorded here before E5 is run. This is a working theory: the closed world of the benchmark is used as a laboratory for its mechanisms, not as a limit on its scope.

## 1. Starting point

The project began from one claim: a decision is only as good as the questions asked before it, and a question is worth what its answer could change about the decision. That claim says what a good question is. It says nothing about when one gets asked, where good questions come from, or why the measurements so far disagree with each other. The sections below rebuild the claim along three routes that arrive at the same structure.

## 2. Route one: inside the value of information

The value of a question is roughly p × Δ: the probability p that an answer would flip the choice, times the loss Δ of choosing wrong if it does. Value peaks when p is near the decision threshold p*, the point where the options are equally good, and falls away on either side.

**Consequence for the benchmark.** The strength check admits a case only if a careful reader, given the context alone, confidently picks the lean. That places the context-implied p well below p*, the regime where asking looks least valuable. The two-world protocol then plays every case with a true prior of 0.5. The plain asker's silence on v4 (it asked in 9 of 37 cases) is therefore consistent with acting on the prior the context gives it; it loses the flip world because the benchmark's prior is higher than the context's.

**What the interactive benchmark measures,** on this reading: vigilance under a reassuring surface, the capacity to keep the prior of a hidden problem higher than the surface suggests. High-reliability organisations cultivate exactly this stance on purpose. The 0.5 prior is a model of it.

**Open tension, not an exception.** That vigilance is right for costly, irreversible decisions and wasteful for cheap, reversible ones, but the score treats both alike. The missing term is Δ in the score itself: a stakes-weighted balanced accuracy. The normative claim that follows is that asking should be triggered by irreversibility, not by felt doubt.

## 3. Route two: signal detection

An asker in conversation makes two decisions with separate thresholds, whether to ask and whether to change course on an answer, on top of a third capacity, knowing where to look.

| Component | Governs | Measured by |
| --- | --- | --- |
| Map of possible flips (sensitivity) | Whether a question, once asked, aims at a crux | crux@k in one-shot lists |
| Probe threshold | Whether to ask at all | Share of dialogues with a question |
| Update threshold | Whether an answer changes the choice | Null-world accuracy among dialogues that asked |

Balanced accuracy merges the three. Separated, the observations fall into place:

- **Pipelines failed** because they worked on the map, which was already near ceiling (crux@5 89% on v4), and premortem moved questions from testing the choice to improving it.
- **On v4 the probe threshold is too lax:** no question in 28 of 37 cases, yet every one of the 9 questions asked found a crux.
- **On test sets 1 and 2 the update threshold was too conservative:** the plain asker ended on the cautious option after an unremarkable answer.

What earlier logs called "drift" and "not asking" are two thresholds of the same asker.

## 4. The two functions of a question

Combining the two routes, a question serves one of two functions depending on where the default sits:

- **Falsification.** When p < p*, the default is to go ahead, and a question looks for a problem.
- **Licensing.** When p > p*, the default is caution, and a question rules a problem out so that the decider may go ahead.

**The test sets measured different functions.** On test sets 1 and 2 the contexts leaned cautious (16 of 23 failed the context check). The default was caution, so the null world tested licensing, and the plain asker failed at it. On v4 the contexts lean the other way. The null world is won without asking (94.6%) and the flip world tests falsification, where the plain asker fails by not asking. The hindsight leakage measured in E2 is a mechanism that pushes p up, into the licensing regime. The inconsistency between sets is systematic: it follows from where the context puts p relative to p*.

## 5. Route three: where the map of flips comes from

The map has two sources:

1. **Warrants in the text.** Every reassurance rests on something: a reading, a document, a forecast, someone's judgement. A good question goes to the warrant, not the claim.
2. **The schema of the decision type.** What usually goes wrong in decisions of this kind: the places an experienced practitioner checks.

**Two phenomena under one concept.** "Outside the frame" was defined on the decider's text. Difficulty depends on the asker's frame, which is the text together with the schema. The v3 cruxes lay outside the text but inside the schema (permissions, contract terms, dependencies), which is why the first question found them. A truly hard crux lies outside both: no warrant in the text points at it, and it is atypical for its kind of decision.

**A second channel of hindsight.** E2 measured textual hindsight: a case written from a report carries the report's warning signs. Investigation reports also do something at the level of society: they turn an unusual failure into a lesson, and a model trained on such reports carries the lesson in its schema. Call this schematic hindsight: a crux taken from a report is easy because of the report. v4 is consistent with it, but the difference is untested and small (crux@5 94% for report cases, 85% for everyday cases). A registry of cruxes would be a deliberate way of growing the schema.

## 6. Resolution, answerers, and what an asker adds

**Area or fact.** A question opens an area, not a fact, and an honest answer surfaces whatever lies in that area. Twins on v4 sit in the same area as their crux (the strength check puts them there), which is why twin@5 rose from about 4% to 35%. It is also why the human labeller, imagining a forthcoming answerer, counted area-level questions that the judge did not. Twin rate indexes a question's breadth. Whether breadth is a cost depends on the answerer.

**Answerers.** The simulated decider answers whatever is asked, honestly; LLM user simulators are known to be over-cooperative. With a forthcoming answerer, broad questions are efficient. With a terse one, precision becomes a separate skill.

**What an asker adds.** The crux is missing from the decider's own description, which marks a gap in the decider's map. An asker's contribution is the difference between the two maps. Its value should be largest for a decider new to the decision type, or for an expert whose prior has drifted down through the normalisation of deviance, and smallest for a calibrated expert.

**A rival explanation for silence.** The plain asker may stay silent not because the value of asking is low but because asking has a social cost: assistants avoid troubling the user. Both accounts predict silence, but they differ under manipulation.
- *Value-of-information account:* asking rises with stakes and irreversibility.
- *Social-cost account:* asking ignores stakes but responds to explicit permission ("please ask me first", "I'm in a hurry").

## 7. Predictions, all testable in the closed world

1. **E5.** On v4, askers prompted to state their lean and what would change it (i1, i2) will have substantially higher flip-world accuracy than i0, at least 60% against i0's 29.7%. Their null-world accuracy will stay close to i0's 94.6%, at least 85%, because v4 is a falsification regime. Recorded before the E5 run.
   *Outcome (2026-12-09, added after the run; the prediction above is unchanged):* held for both arms. i1 scored 91.9% flip and 86.5% null; i2 scored 91.9% and 91.9%. Without the 15 dialogues where the decider broke a rule, i1 scored 90.0% and 88.6%, and i2 94.1% and 94.1%. The remaining flip-world errors are all early stops after one or two questions, which is the false-licensing failure of the update threshold (section 8). See RESULTS.md.
2. On the same case, raising stakes and irreversibility raises the plain asker's asking rate; changing the true probability of a crux, which the asker cannot see, does not.
3. Moving the context-implied prior towards the threshold (for example by removing reassurances) maximises both how often the asker asks and how much asking is worth.
4. Cruxes based on undocumented, novel mechanisms are found less often than documented ones with equal anchoring in the text.
5. Under a terse answerer, twin rate falls, and crux discovery falls more for broad askers than for precise ones.
6. The added value of an asker is largest when the decider persona is inexperienced or normalised.
7. If asking responds to explicit permission but not to stakes, the social-cost account dominates; if the reverse, the value-of-information account does.

## 8. The claim, rebuilt

A decision is bounded less by the questions one could ask than by the policy that decides when to ask. Good asking has three parts:

- a map of possible flips, drawn from the warrants in the text and the schema of the decision type;
- a probe threshold keyed to stakes and irreversibility rather than felt doubt;
- an update threshold that lets a ruled-out problem license action.

**What the theory now explains, connects and predicts:**

- **Explains:** the plain asker's silence on v4; the failure of pipelines; the disagreement between test sets; the ease of frame-external cruxes; the rise in twin rate; the judge being stricter than a person.
- **Connects:** textual and schematic hindsight; vigilance in high-reliability organisations and the 0.5 prior; warrant-checking and schema knowledge; simulator over-cooperation and twin rate.
- **Predicts:** the seven results above.
