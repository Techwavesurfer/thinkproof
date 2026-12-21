# Thinkproof for ChatGPT

Thinkproof runs in ChatGPT as a private plugin with one skill.

## Set it up

1. Open chatgpt.com and go to Plugins → Add → Create plugin. This opens the Plugin Creator.
2. Paste this message, then paste the full text of [instructions.md](instructions.md) below it:

   > Create a private plugin called "Thinkproof" with one skill called "thinkproof". Use the text below as the skill's instructions, word for word.

3. If it asks for a description, use: "Catches fake and wrong citations before you hand in your work. Checks every reference against doi.org, Crossref, OpenAlex and arXiv."

## Use it

Type @Thinkproof before your question. For example:

- @Thinkproof Are these citations real? Here is my bibliography:
- @Thinkproof Does remote work reduce productivity? Answer with checked sources.

Test result: 3 of 3 chat tests passed (20 December 2026).
