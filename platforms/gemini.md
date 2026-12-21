# Thinkproof for Gemini

Thinkproof runs in Gemini as a skill.

## Set it up

1. Open gemini.google.com and go to Customize → Skills → Create (in German: Anpassen → Skills → Erstellen).
2. Fill in the three fields:
   - **Name:** thinkproof
   - **Description:** Catches fake and wrong citations before you hand in your work. Checks every reference against doi.org, Crossref, OpenAlex and arXiv.
   - **Instructions:** the full text of [instructions.md](instructions.md)
3. Click Create.

## Use it

Type @thinkproof before your question. Without it, Gemini may skip the check. For example:

- @thinkproof Are these citations real? Here is my bibliography:

Test result: 3 of 3 chat tests passed (20 December 2026).
