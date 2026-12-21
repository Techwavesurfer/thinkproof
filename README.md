<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/thinkproof-bracket-check-dark.png">
    <img src="assets/thinkproof-bracket-check.png" alt="Thinkproof logo: a check mark inside square brackets" width="120">
  </picture>
</p>

# Thinkproof: catch fake citations before you hand in your work

**Thinkproof is a Claude skill and citation checker. It stops your AI assistant from handing you fake sources, also called hallucinated references.**

You ask an AI for sources for your essay, thesis or report. You get a neat list. Some of those sources may not exist. The author is real, the journal sounds right, the link goes nowhere. If you hand that in, it's your name on it.

Thinkproof is a set of seven skills for Claude. Before Claude gives you an answer with sources, it has to check every one of them. It flags the fake ones, fixes wrong details and tells you how it checked.

<p align="center">
  <img src="assets/demo.png" alt="Three references checked: LeCun, Bengio and Hinton (2015) exists. Smith and Patel (2021) was not found. Kahneman and Tversky (1979) has the wrong pages." width="900">
</p>

## What you get

Paste in a reference list and ask "Are these correct?". You get back something like this:

| # | Reference | Status | What to do |
|---|---|---|---|
| 1 | LeCun, Bengio & Hinton (2015), *Deep learning* | ✅ Exists | Keep it |
| 2 | Smith & Patel (2021), *Cognitive load and trust calibration…* | ❌ Not found | Remove it or replace it |
| 3 | Chopra, Haaland & Roth (2020), *Do people demand fact-checked news?* | ⚠️ Wrong year | Change 2020 to 2022 |

For a not-found source, Thinkproof suggests real papers on the same topic. At the end it tells you how it checked, for example: "Verification: 3 of 3 references checked (web search, 2026-12-20). Result: 1 exists, 1 corrected, 1 not found."

Ask a research question and you get the short answer first, then the evidence, the limits, the sources with links, and the same check line at the end.

## Get started in claude.ai

1. Download the seven skill ZIP files from the [latest release](https://github.com/Techwavesurfer/thinkproof/releases/latest).
2. In claude.ai, open Settings. Switch on "Create and edit files", then upload each ZIP as a skill. Check that all seven are switched on.
3. Start a new chat and ask as usual. Thinkproof starts on its own when sources are involved. If it doesn't, begin your message with "Use Thinkproof:".

## Does it work?

We tested it on four reference lists, 26 references in total. Some were real, some had wrong details, some were made up. Thinkproof got all 26 right ([examples/](examples/)).

| Input | Result |
|---|---|
| 8 real references (APA, IEEE, arXiv) | all 8 found |
| 6 made-up references that look like typical AI inventions | all 6 flagged as not found |
| 8 mixed: wrong year, a DOI that belongs to another paper, 2 made up | every problem named, with the correct record or real alternatives |
| 4 lesser-known and recent (2022–2025): 2 real, 1 wrong year, 1 made up | 2 found, 1 year corrected, 1 flagged |

We also tested it in the normal claude.ai chat with three cases: a made-up source, a wrong year and an open research question. All three passed.

We ran the same three chat tests in Gemini and ChatGPT on 20 December 2026, once each:

- Gemini: 3 of 3 passed
- ChatGPT: 3 of 3 passed

We also asked Claude the same questions with and without Thinkproof, three times each. Claude often spots a made-up source on its own. The difference is in how it checks. In the made-up source test, Claude without Thinkproof sometimes judged the list from memory when it couldn't reach the databases. With Thinkproof, it looked the sources up every time.

## How it works

Thinkproof makes Claude work in six steps:

```
sharpen the question → plan → log every source → CHECK THE SOURCES → answer first → look for weak spots
```

Step 4 is the important one. Claude can't skip it. If a source fails the check, Claude has to fix it or drop it before you see the answer.

The check looks each reference up in four free scholarly databases: Crossref, OpenAlex, arXiv and Semantic Scholar. Where those can't be reached, as in the claude.ai chat, Claude checks by web search instead and tells you so.

| Skill | What it does |
|---|---|
| `using-thinkproof` | Turns the six steps on for research, analysis and anything with sources |
| `sharpen-the-question` | Turns a vague request into one clear question: who is it for and what will they decide? |
| `research-plan` | Splits the question into smaller ones, picks where to search, and also searches for evidence against the answer |
| `source-log` | Writes down every claim with the exact source behind it, while working |
| `verify-before-delivery` | The check. Every reference and every number, before anything is delivered |
| `answer-first-report` | Answer in the first lines, then evidence, limits, sources and the check line |
| `red-team-review` | Reads the draft like a sceptical expert and fixes what it finds |

## Also for ChatGPT and Gemini

Both use the same [instructions](platforms/instructions.md) and check references with their own web search.

- **ChatGPT:** go to Plugins → Add → Create plugin and ask for a private plugin called "Thinkproof" with one skill, using our instructions. Then type @Thinkproof before your question. [Step by step](platforms/chatgpt.md)
- **Gemini:** go to Customize → Skills → Create, name the skill "thinkproof" and paste our instructions. Then type @thinkproof before your question. Without it, Gemini may skip the check. [Step by step](platforms/gemini.md)

## Install for Claude Code

**Claude Code**

```bash
claude plugin marketplace add Techwavesurfer/thinkproof
claude plugin install thinkproof@thinkproof
```

**Local test from a clone**

```bash
claude --plugin-dir ./thinkproof
```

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
PRIVACY.md, SUPPORT.md            what data leaves your computer, how to get help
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
