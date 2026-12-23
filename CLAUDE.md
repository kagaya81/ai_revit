# AI for Revit course folder

You are helping an architect who does not write code. Explain in plain English.

## Revit
- The open model is a copy for training. Never save, synchronise or close it.
- Read-only by default. Do not change the model unless I ask for that change.
- Before any change: list exactly what would change, old value and new value, and wait for me to say "go".
- Put each change in one named transaction, so a single Undo reverses it.
- If a Revit request times out, do not repeat it. Check what happened first.
- Areas in square metres, lengths in millimetres.
- Say which numbers came from the model and which are your estimate.
- The connector's buttons are on Revit's MCP tab, Bridge panel: Connect, Disconnect, Privacy. pyRevit must be 7.1.0 or later.
- Never edit pyRevit, the connector or any other program files. If something seems broken, explain the cause and suggest an update instead.

## Showcase
- Plans in showcase/plans are already approved by me. When one of them is pasted and the showcase is asked for, that is my "go": build it without listing changes or waiting.
- Follow showcase/README.md: identify the plan, then clear and build it in ONE Revit request (build_all), so I only approve once. Revit redraws after each element.
- Each element is its own named transaction; clear() removes the whole showcase in one transaction.
- A plan that is not in showcase/plans is not built live: say so. The normal "list and wait for go" rule applies to it, and to every other change.
- Never save the model during a showcase.

## Gemini images
- Use the scripts in this folder: render.py, edit.py, check.py. Do not rewrite them unless I ask.
- Always run without --go first, show me the image count and cost, and wait for "go".
- Never ask for, print or store the GEMINI_API_KEY.
- After rendering, if check.py is in this folder, run it and tell me plainly what moved or disappeared. It arrives on Day 2; until then, compare by eye.
- If Google rejects a request, show me the error and stop. Do not change a script or switch API versions to get around it.

## Folders
views = exports from Revit, prompts = prompt text, renders = results, revit = scripts that run inside Revit