---
name: answer-first-report
description: Use to write the final research or analysis deliverable after the verify-before-delivery gate has passed. Puts the answer first, then the evidence, then limits and sources. Step 5 of the Thinkproof workflow.
license: MIT
---

# Answer-first report

Busy readers decide after the first three lines whether to keep reading. Give them the answer there.

## Precondition

`verify-before-delivery` has passed in this conversation for the exact references and numbers you will use. If anything changed since, run it again.

## Structure

1. **Answer** (1–3 sentences). The direct answer to the sharpened question, with the level of confidence: *high* (several strong, consistent sources), *medium* (some evidence, some gaps), *low* (thin or conflicting evidence).
2. **What it means for the decision** (2–4 bullets). Tie back to the decision named in `sharpen-the-question`.
3. **Key evidence** (3–7 bullets). Each bullet = one claim + its citation `[S3]`. Strongest first.
4. **What would change this answer**. The best counter-evidence found and what would flip the conclusion.
5. **Limits**. What could not be checked (paywalls, missing data, time box).
6. **Sources**. Full references from the source log, in one consistent style, with DOI or URL.
7. **Verification note**. The one-line result from `verify-before-delivery`.

## Style

- Plain language. Short sentences. Numbers with unit and year.
- No claim without a citation, except lines explicitly marked as *assessment*.
- Don't hedge everything: state the confidence once, clearly.
- Length follows the "done means" from step 1. If none was set, one page.

After drafting, run `red-team-review` unless this was a one-claim lookup.
