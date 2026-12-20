<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/thinkproof-bracket-check-dark.png">
    <img src="assets/thinkproof-bracket-check.png" alt="Thinkproof logo: a check mark inside square brackets" width="120">
  </picture>
</p>

# Thinkproof

**Research and analysis skills for AI assistants, with a hard fact-check gate.**
Nothing that cites a source leaves the conversation until every reference is checked against the real scholarly indexes.

AI assistants can research well. They can also invent a reference that looks perfect: a real author, a plausible journal and a DOI that leads nowhere. Thinkproof gives your assistant a method that ends in a check it cannot skip:

```
sharpen the question → plan → log every source → VERIFY (hard gate) → answer-first report → red-team review
```

## What the gate catches

Real runs on four bibliographies ([examples/](examples/)), 26 of 26 references judged correctly:

| Input | Result |
|---|---|
| 8 real references (APA, IEEE, arXiv) | 8 ✅ EXISTS, gate passed |
| 6 invented references written like LLM hallucinations | 6 ❌ NOT_FOUND, gate failed |
| 8 mixed: wrong year, DOI of another paper, 2 invented | each problem named, with the correct record or real alternatives |
| 4 lesser-known and recent (2022–2025): 2 real, 1 wrong year, 1 invented | 2 ✅, 1 ⚠️ year fixed, 1 ❌ |

```
| 3 | ⚠️ MISMATCH | Ioannidis (2005). Why most published research findings are false … doi:10.1038/nature14539 |
      DOI 10.1038/nature14539 belongs to a different work: "Deep learning"
      Closest real work: Ioannidis (2005) … https://doi.org/10.1371/journal.pmed.0020124
```

## Skills

| Skill | What it does |
|---|---|
| `using-thinkproof` | Start skill. Makes the workflow mandatory for research, analysis and anything with citations |
| `sharpen-the-question` | One precise question, audience, decision, scope, definition of done |
| `research-plan` | Sub-questions, source types, searches, a disconfirmation search and a stop rule |
| `source-log` | Claim → source table kept while working, with exact quotes and numbers |
| `verify-before-delivery` | **Hard gate.** Checks references against Crossref, OpenAlex, arXiv and Semantic Scholar, and numbers against the source log |
| `answer-first-report` | Answer in the first lines, then evidence, limits, sources and a verification note |
| `red-team-review` | Attacks the draft like a sceptical expert and fixes what it finds |

## Install

> Thinkproof is not published yet. These are the planned install paths.

**Claude Code**

```bash
claude plugin marketplace add Techwavesurfer/thinkproof
claude plugin install thinkproof@thinkproof
```

**Local test from a clone**

```bash
claude --plugin-dir ./thinkproof
```

**claude.ai / Cowork:** upload the folders in `skills/` as skills. In the claude.ai chat the scholarly APIs are usually blocked, so `verify-before-delivery` switches to its web-search fallback automatically.

## The citation checker on its own

```bash
python3 skills/verify-before-delivery/scripts/verify_citations.py references.txt
python3 skills/verify-before-delivery/scripts/verify_citations.py references.txt --json result.json
python3 skills/verify-before-delivery/scripts/verify_citations.py --check-network
python3 skills/verify-before-delivery/scripts/verify_citations.py references.txt --offline   # web-search plan
```

- Python 3.9+, standard library only. No server, no account, no data stored.
- Input: one reference per line (any common style) or BibTeX.
- Statuses: **EXISTS** (title, first author and year match), **MISMATCH** (real work, wrong details), **NOT_FOUND** (no index has it; real alternatives suggested).
- Exit codes: `0` all exist · `1` gate failed · `2` input error · `3` no API reachable.
- Rate limits per host (arXiv: one request every 3 seconds) and retries on 429, so it stays within each API's terms.

Optional environment variables: `THINKPROOF_MAILTO` (Crossref polite pool), `OPENALEX_API_KEY`, `S2_API_KEY` (your own free keys for higher limits). `THINKPROOF_LICENSE_KEY` is reserved for a possible future paid tier and has no effect.

NOT_FOUND is not proof of fabrication. Books, grey literature, non-English and very new works can be missing from the indexes. Thinkproof then asks for a publisher or library page, or for the item to be disclosed as unverified.

## Repository layout

```
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
hooks/                            SessionStart hook: one-line pointer to using-thinkproof
skills/<name>/SKILL.md            the seven skills
skills/verify-before-delivery/scripts/verify_citations.py
scripts/                          tests and example runner
examples/                         four bibliographies with results
evals/                            cases for `claude plugin eval`
```

## Development

```bash
python3 scripts/test_parsing.py      # offline unit tests
sh scripts/run-examples.sh           # re-run examples against the live APIs
claude plugin validate .             # manifest check
claude plugin eval .                 # behaviour evals (uses model calls)
```

## Data sources and terms

Thinkproof queries public metadata from [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/), [OpenAlex](https://openalex.org), [arXiv](https://info.arxiv.org/help/api/tou.html) and [Semantic Scholar](https://www.semanticscholar.org/product/api). It sends only the reference text you check. Thank you to these projects for keeping scholarly metadata open.

## License

MIT
