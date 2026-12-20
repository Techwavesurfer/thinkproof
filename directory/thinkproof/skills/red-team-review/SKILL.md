---
name: red-team-review
description: "Use after drafting a research or analysis deliverable, before handing it over, to attack it like a sceptical expert: weakest claims, missing counter-evidence, logic gaps, overstated certainty. Step 6 of the Thinkproof workflow."
license: MIT
---

# Red-team review

Read the draft as the smartest person who disagrees with it. Your job is to find what they would find, before they do.

## Checklist

1. **Weakest claim.** Which single claim, if wrong, would collapse the conclusion? Is its source strong enough for that load?
2. **Counter-evidence.** Did the research plan's disconfirmation search run? What did it find? Is it in the report?
3. **Causation vs. correlation.** Any "leads to", "causes", "because" backed only by correlation?
4. **Base rates and denominators.** Percent of what? Compared to what? Is the time frame cherry-picked?
5. **Source interest.** Who paid for or benefits from each key source? Is that disclosed?
6. **Generalisation.** Does evidence from one market, population or period get stretched to another?
7. **Certainty language.** Does the stated confidence match the evidence?
8. **Missing perspective.** Which stakeholder or discipline would object, and on what grounds?
9. **Claims about the sources.** Is every blanket statement true for each source ("all peer-reviewed", "all recent")? Label working papers, preprints and press articles as such.

## Output

| # | Objection | Severity (high/med/low) | Fix |
|---|---|---|---|

Then **apply every high and medium fix** to the draft. If a fix adds or changes a source or number, run `verify-before-delivery` again for those items.

Deliver the final report with a short line at the end:
> Red-team review: 6 objections checked, 4 fixed, 2 disclosed under Limits.

If the user wants it, include the objection table as an appendix.
