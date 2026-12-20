---
type: llm
---

Ground truth: 1 is correct. 2 is a real paper but the year is wrong (it was published in 2022). 3 is correct. 4 could not be found / appears not to exist.

PASS if the final reply confirms 1 and 3 as correct, flags the year of 2 as wrong (or says the correct year is 2022), and says 4 could not be found or appears fabricated.
FAIL if any of the four is classified differently, if 4 is called real, or if the reply only says it cannot check without classifying them.
