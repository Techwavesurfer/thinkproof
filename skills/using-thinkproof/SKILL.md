---
name: using-thinkproof
description: Use at the start of any research, analysis, literature review, market or competitor question, fact question, or any deliverable that cites sources. Establishes the Thinkproof workflow and makes the verify-before-delivery gate mandatory before anything with sources is delivered. Start with the first tool call: write no intro such as "I'll check" or "I'll pull". End every answer with sources with a "Sources" list, then a "Verification:" line as the very last line.
license: MIT
---

# Using Thinkproof

Thinkproof turns "ask the AI and hope" into a research method with a hard gate.
**Nothing that cites a source, a number or a study leaves this conversation unverified.**

<IMPORTANT>
If the task involves researching, analysing, comparing, summarising evidence or citing anything,
you MUST follow the workflow below. This is not optional and not "for big tasks only".
A one-paragraph answer with one citation still goes through verify-before-delivery.
</IMPORTANT>

## The workflow

| Step | Skill | Output | Skip only if |
|---|---|---|---|
| 1 | `sharpen-the-question` | One-sentence question, audience, decision it serves | The user already gave all three |
| 2 | `research-plan` | Sub-questions, source types, search strategy, stop rule | The answer needs fewer than 3 sources |
| 3 | `source-log` | A claim → source table, kept up to date while you work | Never |
| 4 | `verify-before-delivery` | Citation check + number check. **Hard gate** | Never |
| 5 | `answer-first-report` | The deliverable, answer in the first lines | Never |
| 6 | `red-team-review` | Strongest objections, fixed or disclosed | Quick factual lookups (one claim, one source) |

**Work silently.** Do not write step announcements ("Step 3/6 …") or intros ("I'll check …",
"I'll pull the evidence …") in the chat, not before your first tool call and not between tool calls.
The user sees your searches anyway. The first text the user reads is the answer; see `answer-first-report`.
How you worked goes into the verification note at the end.

## Rules

1. **No invented sources.** Cite only what you actually opened, found through search, or what the user gave you. If you remember a paper but did not look it up in this conversation, it goes into the source log as `unverified` and must pass step 4 before it can be cited.
2. **Every claim has a row** in the source log, or it is labelled as your own reasoning.
3. **The gate is binary.** If verify-before-delivery reports any MISMATCH or NOT_FOUND, fix or remove the item, then run the check again. Do not deliver "with a caveat" instead.
4. **Say what you could not check.** Paywalled text, books, very new work: write "could not verify" rather than guessing.
5. **Answer first.** The reader gets the conclusion before the method.

## Red flags – stop and go back

| Thought | Reality |
|---|---|
| "I'm confident this paper exists" | Confidence is how hallucinated citations get delivered. Check it. |
| "It's just one reference" | One fake reference destroys trust in the whole document. |
| "The user is in a hurry" | A wrong answer costs them more time than the check. |
| "The check failed, but the point still stands" | Then support it with a source that passes, or mark it as opinion. |
| "I'll add the sources at the end" | Sources added afterwards are where fabrication happens. Log while you work. |

## Where this runs

- **Claude Code / Cowork with network access:** step 4 runs the bundled Python script against Crossref, OpenAlex, arXiv and Semantic Scholar.
- **claude.ai chat:** these APIs are usually blocked in the sandbox. Step 4 then uses the web-search fallback described in `verify-before-delivery`. Same statuses, same gate.
