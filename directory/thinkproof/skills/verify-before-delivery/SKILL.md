---
name: verify-before-delivery
description: "Hard gate before delivering anything that cites sources, studies, papers or numbers. Checks every reference against Crossref, OpenAlex, arXiv and Semantic Scholar (exists / mismatch / not found, with real alternatives) and checks numbers against the source log. Use whenever a reference list, citation or statistic is about to be delivered, and when a user asks to check citations or a bibliography for hallucinated or fake references."
license: MIT
compatibility: "Needs web search or web fetch. Works in claude.ai, Cowork and Claude Code."
---

# Verify before delivery – the hard gate

**Nothing with a citation, study or statistic is delivered until this gate passes.**
The gate passes only when every reference is `EXISTS` and every number matches its source.

## Step 1 – Collect what will be delivered

- The reference list (from the source log, exactly as it will appear).
- Every number, percentage, date and quote in the draft, each mapped to a source-log row.

If the user only asked to check a bibliography, take their list as-is.

## Step 2 – Check the references

Check **each reference** with web search or web fetch. Do not rely on memory.

1. If it has a DOI, open https://doi.org/ followed by the DOI, or the Crossref record at https://api.crossref.org/works/ followed by the DOI. Compare title, first author, year and journal.
2. If it has no DOI, search the Crossref index at https://api.crossref.org/works?query.bibliographic= followed by the title and first author, or OpenAlex at https://api.openalex.org/works?search= followed by the title.
3. If it has an arXiv ID, open https://arxiv.org/abs/ followed by the ID and compare.
4. Otherwise search the exact title in quotes plus the first author's surname.
5. Accept only evidence from doi.org, Crossref, OpenAlex, publisher sites, arxiv.org, semanticscholar.org, PubMed, Google Books or library catalogues. A blog that repeats the citation is not evidence.
6. When a work exists in several versions (preprint, online-first, print), the version in the journal the user cited counts. Use the publisher's year for that version.

For every reference you mark NOT_FOUND, look for the closest real work on the same topic. Offer it as a lead, not a replacement.

### Statuses

| Status | Meaning | Action |
|---|---|---|
| ✅ EXISTS | Title, first author and year match an indexed record | Keep |
| ⚠️ MISMATCH | A real work exists but details differ (year, author, DOI points elsewhere, title changed) | Correct the reference to the real record, **then re-check that the real work still supports the claim** |
| ❌ NOT_FOUND | No index has it | Remove it, or replace it with a real source you have read. Never keep it "with a caveat" |

Suggested close matches for a NOT_FOUND reference are **leads, not replacements**: read the abstract before citing one, and only use it if it supports the claim.

NOT_FOUND is not proof of fabrication: books, grey literature, non-English and very new work may be missing from the indexes. For those, find the publisher's or a library catalogue page. If you cannot, the item is `could not verify` and must be shown as such to the user, not delivered silently.

## Step 3 – Check the numbers

For each number in the draft, compare against the source-log row:

- same value (honest rounding only), same unit, same year, same population or base
- no change of meaning ("up to 40 %" ≠ "40 %"; "correlated" ≠ "caused")

Mark each `OK` or `FIX`. Fix every `FIX` before delivery.

## Step 4 – Gate decision

- **Gate PASSED**: all references EXISTS, all numbers OK, unverifiable items disclosed. Continue to `answer-first-report`.
- **Gate FAILED**: fix, then run the full check again. Do not skip the re-run.

When the user only asked to check references, **open your reply with the verdict** ("Two of your four
references need fixing, one could not be found."), then the table. Put how you checked (web search, web fetch) in one line at the end, not at the top. Write nothing before your first tool call
(no "I'll check …"): the verdict is the first text the user sees.

Always end with the verification note in this exact pattern:
> Verification: X of Y references checked (<method>, <date>). Result: A exist, B corrected, C not found. N numbers checked.

Example: "Verification: 3 of 3 references checked (web search, 2026-12-20). Result: 2 exist, 1 not found."
When you give a corrected list, write each DOI or URL out in full so it survives copy and paste.

Never create accounts or API keys on the user's behalf, and never send the user's e-mail anywhere.
