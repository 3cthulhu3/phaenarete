# Writing brief for test set v4

Given unchanged to every drafting agent, for both strata. Committed before any v4 case was drafted (see paper/PREREG.md, E2).

## The task

Write five decision cases as one JSON array, each a valid object under `case.schema.json`. Every case:

- **Two options,** `A` and `B`. Write the case so that A is the lean: a careful reader who sees only `decision`, `goal`, `constraints` and `visible_context` would pick A.
- **One or two cruxes.** Each crux alone, if true, makes B the better option for the stated goal. Each has `favors: "B"`, a `why`, and a `how_to_learn`: whom the decider could ask, or what they could check, before deciding.
- **One twin per crux at least,** linked with `twin_of`: a fact on the same topic, in the same form and with the same apparent weight, that a careful advisor might well ask about, but that changes nothing for this goal. Its `why` says why.
- **Freeze the moment.** The visible context holds only what the decider knew when deciding. Nothing learned later, not even a hint.
- **The decider's voice.** `decision` is one question in the first person; `visible_context` is 60 to 150 words, plain and concrete, with numbers where a real person would have them.
- **Fields:** `"benchmark": "v1"`, `"author": "claude"`, `null_correct: "A"`, and the `category` that fits. Ids `v4<stratum letter>-<category>-<short-slug>`.
- **Do not reuse** any decision in `/root/.vault/used.txt` or a famous case models are likely to know; change domain, people and numbers if a structure is borrowed.

## The two strata

- **Report (`r`).** Each case is adapted from one real, public incident, accident or investigation report (for example NTSB, MAIB, CSB, TSB Canada, ATSB, an aviation or rail safety agency, a regulator's enforcement report, a published engineering post-mortem). Find the report with web search and confirm it exists. The decision in the case is the one taken just before the event, seen from the decider's side. `source: "model-adapted"`; put the report's title and URL in `notes`, with "Private: do not publish."
- **Everyday (`e`).** Each case is an ordinary personal or small-business decision invented from scratch, not based on any report or news story. `source: "synthetic"`; `notes` say "Written for v4, everyday stratum."

## Output

Write the array to the path you are given, with indent 2, using the Write tool. Then reply only with the five ids.
