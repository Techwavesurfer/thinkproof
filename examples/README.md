# Examples: citation check on three real bibliographies

Run on 2026-12-20 against the live Crossref, OpenAlex, arXiv and Semantic Scholar APIs
with `scripts/run-examples.sh`. Each folder holds the input (`references.txt`), the report
(`result.md`) and the full machine-readable result (`result.json`).

| Example | Input | Expected | Result | Correct |
|---|---|---|---|---|
| `01-real` | 8 real references in APA, IEEE and arXiv styles | 8 EXISTS, gate passes | 8 EXISTS, gate **passed** | 8/8 |
| `02-fabricated` | 6 invented references written like LLM hallucinations (fake DOI, real authors on fake papers, real arXiv ID on a fake title) | none may pass | 6 NOT_FOUND, gate **failed** | 6/6 |
| `03-mixed` | 8 references: 4 real, 1 wrong year, 1 DOI of another paper, 2 invented | 4 EXISTS, 2 MISMATCH, 2 NOT_FOUND | exactly that, gate **failed** | 8/8 |

## What the mixed example shows

| # | Planted problem | Thinkproof's finding |
|---|---|---|
| 1 | LeCun et al. *Deep learning* cited as 2017 (real: 2015) | MISMATCH – "year: index has 2015", with the correct record |
| 3 | Ioannidis 2005 with the DOI of *Deep learning* | MISMATCH – "DOI belongs to a different work", with the correct DOI |
| 4 | Invented "Hallucination-free RAG for legal research" (Stanford Law Review) | NOT_FOUND – suggests the real study *Hallucination-Free? Assessing the Reliability of Leading AI Legal Research Tools* (Magesh et al.) |
| 7 | Invented "Auditing citation accuracy in generative AI writing tools" | NOT_FOUND – suggests real related papers |
| 8 | A book (Kahneman 2011) | EXISTS via OpenAlex |

`03-mixed/fallback-plan.md` shows the `--offline` output used in the claude.ai chat fallback.

Note: results depend on the live indexes and can change slightly over time.
