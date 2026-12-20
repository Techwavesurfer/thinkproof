#!/bin/sh
# Thinkproof SessionStart hook.
# Adds one short pointer to the session context. It does not load the whole
# using-thinkproof skill, so coding sessions are not burdened with research rules.
# Uses only the printf builtin (no PATH lookups), like superpowers' hook.
printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"Thinkproof is installed. For any research, analysis, literature review, market or fact question, or any deliverable that cites sources, invoke the thinkproof:using-thinkproof skill before answering. Its verify-before-delivery gate is mandatory before anything with sources is delivered."}}'
