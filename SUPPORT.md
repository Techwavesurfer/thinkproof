# Support

Found a problem or have a question? Open an issue: https://github.com/Techwavesurfer/thinkproof/issues

## If Thinkproof got something wrong

Please include:

1. **Where you used it:** claude.ai chat, Claude Code or Cowork.
2. **The reference or question** you gave it, copied as text.
3. **What it said**, copied as text or as a screenshot.
4. **What is actually right**, with a link if you have one (publisher page, DOI, library record).

Most mistakes come from one of these, so it helps to say which you suspect:

- A real source was marked **not found**. This happens with books, reports, non-English work and very new papers that the databases don't list yet.
- A fake source was marked **exists**. This is the one we most want to hear about.
- Thinkproof didn't start. In claude.ai, check that all seven skills are switched on, or begin your message with "Use Thinkproof:".

## If the citation checker script fails

Run this and paste the output into the issue:

```bash
python3 skills/verify-before-delivery/scripts/verify_citations.py --version
python3 skills/verify-before-delivery/scripts/verify_citations.py --check-network
```

Please don't post private documents, API keys or personal data in an issue. Issues are public.
