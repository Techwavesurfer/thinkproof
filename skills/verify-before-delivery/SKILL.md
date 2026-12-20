---
name: verify-before-delivery
description: Hard gate before delivering anything that cites sources, studies, papers or numbers. Checks every reference against Crossref, OpenAlex, arXiv and Semantic Scholar (exists / mismatch / not found, with real alternatives) and checks numbers against the source log. Use whenever a reference list, citation or statistic is about to be delivered, and when a user asks to check citations or a bibliography for hallucinated or fake references.
license: MIT
compatibility: Script mode needs Python 3.9+ and network access to api.crossref.org, api.openalex.org, export.arxiv.org and api.semanticscholar.org (Claude Code, Cowork with network access). Elsewhere, such as claude.ai chat, the skill falls back to web search.
---

# Verify before delivery – the hard gate

**Nothing with a citation, study or statistic is delivered until this gate passes.**
The gate passes only when every reference is `EXISTS` and every number matches its source.

## Step 1 – Collect what will be delivered

- The reference list (from the source log, exactly as it will appear).
- Every number, percentage, date and quote in the draft, each mapped to a source-log row.

If the user only asked to check a bibliography, take their list as-is.

## Step 2 – Check the references

### Script mode (preferred)

Save the references to a text file, one per line, then run:

```bash
python3 "<this skill's directory>/scripts/verify_citations.py" references.txt --json check.json
```

`<this skill's directory>` is the folder this SKILL.md is in (in a Claude Code plugin: `${CLAUDE_PLUGIN_ROOT}/skills/verify-before-delivery`).
The script prints a Markdown table. Exit code 0 = all exist, 1 = gate failed, 3 = no API reachable.

If unsure whether the network allows it, run `--check-network` first. If it reports `"mode": "fallback"` or the script exits with 3, use fallback mode.

### Fallback mode (claude.ai chat or no network)

Run the script with `--offline` (if Python is available) to get a per-reference search plan, or build the plan yourself. Then, **for each reference**, use web search:

1. If it has a DOI, look up `https://doi.org/<DOI>` or search the DOI. Compare title, first author and year.
2. If it has an arXiv ID, look up `arxiv.org/abs/<ID>` and compare.
3. Otherwise search the exact title in quotes plus the first author's surname.
4. Accept only evidence from doi.org, publisher sites, arxiv.org, openalex.org, semanticscholar.org, PubMed, Google Books, library catalogues. A blog that repeats the citation is not evidence.

Assign the same statuses as the script and say in the report: *"Checked by web search (fallback mode)."*

### Statuses

| Status | Meaning | Action |
|---|---|---|
| ✅ EXISTS | Title, first author and year match an indexed record | Keep |
| ⚠️ MISMATCH | A real work exists but details differ (year, author, DOI points elsewhere, title changed) | Correct the reference to the real record, **then re-check that the real work still supports the claim** |
| ❌ NOT_FOUND | No index has it | Remove it, or replace it with a real source you have read. Never keep it "with a caveat" |

The script suggests real works close to each NOT_FOUND reference. They are **leads, not replacements**: read the abstract before citing one, and only use it if it supports the claim.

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
references need fixing, one could not be found."), then the table. Put how you checked (script or web-search
fallback, blocked APIs) in one line at the end, not at the top. Write nothing before your first tool call
(no "I'll check …"): the verdict is the first text the user sees.

Always end with the verification note in this exact pattern:
> Verification: X of Y references checked (<method>, <date>). Result: A exist, B corrected, C not found. N numbers checked.

Example: "Verification: 3 of 3 references checked (web search, fallback mode, 2026-12-20). Result: 2 exist, 1 not found."
When you give a corrected list, write each DOI or URL out in full so it survives copy and paste.

## Optional settings (environment variables)

- `THINKPROOF_MAILTO` – contact e-mail for Crossref's polite pool (faster, more reliable). Only set it if the user wants to.
- `OPENALEX_API_KEY`, `S2_API_KEY` – the user's own free keys for higher limits.
- `THINKPROOF_LICENSE_KEY` – reserved for a future paid tier. It has no effect in this version.

Never create accounts or API keys on the user's behalf, and never send the user's e-mail anywhere unless they ask you to.
