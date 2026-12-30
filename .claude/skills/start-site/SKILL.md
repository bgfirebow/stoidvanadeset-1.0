---
name: start-site
description: Starts the "Сто и 12" website and does nothing else.
disable-model-invocation: true
allowed-tools: mcp__Claude_Browser__preview_start
---

Start the site. Nothing else.

1. Call `mcp__Claude_Browser__preview_start` once with `{"name": "sto12"}`. If the site is already running, this simply reuses it.
2. Reply with one line: `The site is running: http://localhost:5112`

The user asked for only this, so make no other tool call: no task list, no wrap-up, no screenshots, page reads, logs, console or status checks, no background commands, no file reads or edits, no follow-up suggestions.

If the start call itself returns an error, reply with that error in one line and stop. Do not investigate or try to fix it unless the user asks.
