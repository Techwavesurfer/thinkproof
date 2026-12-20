---
name: answer-first-report
description: Use to write the final research or analysis deliverable after the verify-before-delivery gate has passed. Puts the answer first, then the evidence, then limits and sources. Step 5 of the Thinkproof workflow.
license: MIT
---

# Answer-first report

Busy readers decide after the first three lines whether to keep reading. Give them the answer there.

## Precondition

`verify-before-delivery` has passed in this conversation for the exact references and numbers you will use. If anything changed since, run it again.

## The first-line rule

**The first sentence of the final message is the answer to the question.** Not a heading about method,
not "Steps 4–6 done", not "The APIs were blocked so I used web search". Everything about how you worked
(steps, tools, fallback mode, verification) goes into the verification note **at the end**.

This also applies to text before and between tool calls: write none. No "I'll check …", no "Step 1/6 …".

Before sending, read your first two lines. If they don't answer the question, rewrite them.

## Structure

1. **Answer** (1–3 sentences). The direct answer to the sharpened question, with the level of confidence: *high* (several strong, consistent sources), *medium* (some evidence, some gaps), *low* (thin or conflicting evidence).
2. **What it means for the decision** (2–4 bullets). Tie back to the decision named in `sharpen-the-question`.
3. **Key evidence** (3–7 bullets). Each bullet = one claim + its citation `[S3]`. Strongest first.
4. **What would change this answer**. The best counter-evidence found and what would flip the conclusion.
5. **Limits**. What could not be checked (paywalls, missing data, time box).
6. **Sources** (always, even when the chat shows inline citation chips). A heading "Sources", then one line
   per source: authors, year, title, journal or publisher, and the full `https://doi.org/…` or URL written out.
   Chips get lost when the user copies the answer; this list does not.
7. **Verification note** (last line, exact pattern):
   `Verification: X of Y references checked (<method>, <date>). Result: A exist, B corrected, C not found. N numbers checked.`
   Method is "Crossref/OpenAlex/arXiv/Semantic Scholar" or "web search, fallback mode".

**Fixed ending.** The message ends with: Sources, then the verification note, nothing after it.
If you want to offer a follow-up ("Want a one-page doc?"), put it before Sources or leave it out.

## Style

- Plain language. Short sentences. Numbers with unit and year.
- No claim without a citation, except lines explicitly marked as *assessment*.
- Don't hedge everything: state the confidence once, clearly.
- Length follows the "done means" from step 1. If none was set, one page.

After drafting, run `red-team-review` unless this was a one-claim lookup.
