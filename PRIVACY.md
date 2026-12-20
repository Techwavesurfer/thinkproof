# Privacy

Thinkproof does not collect, store or sell any data. It has no server, no account and no tracking.

## What leaves your computer

Only when Thinkproof checks a reference, and only the reference itself:

- **In Claude Code or Cowork**, the citation checker sends the reference text (title, authors, year, DOI) to four public scholarly databases to look it up: [Crossref](https://www.crossref.org/privacy/), [OpenAlex](https://openalex.org), [arXiv](https://info.arxiv.org/help/policies/privacy_policy.html) and [Semantic Scholar](https://www.semanticscholar.org/privacy). Each one handles that request under its own privacy policy.
- **In the claude.ai chat**, Claude checks references with its normal web search. That runs inside Claude, under [Anthropic's privacy policy](https://www.anthropic.com/legal/privacy).

The rest of your conversation, your documents and your files are never sent anywhere by Thinkproof.

## Optional settings

If you set `THINKPROOF_MAILTO`, that email address is sent along with the lookups, as Crossref and OpenAlex ask. If you set `OPENALEX_API_KEY` or `S2_API_KEY`, each key goes only to OpenAlex or Semantic Scholar. All of these are optional, and Thinkproof doesn't save them.

## Files

Thinkproof keeps lookup results in memory only while it runs. It writes a file only when you ask for one with `--json` or `--out`.

## Questions

Open an issue: https://github.com/Techwavesurfer/thinkproof/issues
