---
name: source-log
description: "Use while researching to record every claim with the exact source that supports it, as you go. Produces the claim-to-source table that verify-before-delivery checks. Step 3 of the Thinkproof workflow."
license: MIT
---

# Source log

Every factual claim you plan to deliver gets a row **at the moment you find it**, not at the end.

## The table

Keep it in a file (`sources.md` in Claude Code / Cowork) or in a running block in chat.

| ID | Claim (as you will state it) | Source (full reference) | Where exactly | Quote or number as in source | Status |
|---|---|---|---|---|---|
| S1 | Global X grew 12% in 2025 | Org, *Report title*, 2026, URL | p. 14, table 3 | "grew by 12.1 %" | found |

**Status values**

- `found` – you opened the source in this conversation and saw the claim
- `user` – provided by the user
- `unverified` – from memory or a secondary mention; must pass verify-before-delivery or be removed
- `own reasoning` – your inference; label it as such in the deliverable

## Rules

1. **Copy numbers exactly** as the source states them, with unit, year and base. Rounding happens only in the deliverable, and the rounding must be honest (12.1 % → "about 12 %", not "over 15 %").
2. **One claim, one row.** Do not let one source silently support three claims it does not contain.
3. **Secondary citations**: if article A cites study B, log B only after you checked B itself; otherwise log "A, citing B".
4. **Conflicts**: when sources disagree, keep both rows and note the conflict. Do not pick the convenient one silently.
5. **Bibliography = log.** The reference list of the deliverable is generated from this table, so verify-before-delivery checks exactly what will be delivered.
