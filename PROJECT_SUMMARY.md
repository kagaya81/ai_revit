# AI for Revit: Project Summary

*Use this guide to move the project to another PC and as the base for a CET course. Written 23 Dec 2026.*

---

## 1. What this project does

An architect who does not write code uses **Claude Code** (an AI assistant on the desktop) to work with **Autodesk Revit** in plain English. Claude reaches Revit through a **connector** that runs inside pyRevit.

| Capability | What it looks like | Status |
|---|---|---|
| Read the model | "Which model is open?", room list to Excel, drawing-set health check, office-standard check | Working (`revit/rooms.py`, `audit.py`, `standard.py`) |
| Export views | 3D views saved as PNG to `views/` | Working (`revit/export.py`) |
| Photoreal renders | Revit view → Google Gemini image model → `renders/`, with the cost shown first | Working (`render.py`, about US$0.05 per 2K image) |
| Floor plan to 3D model | Paste a plan image; Claude traces it and builds the walls, doors, windows, openings and floor | Working: about 10–20 min to trace, then seconds to build |
| Live showcase | A pre-traced plan is pasted; Revit builds it element by element while the audience watches | Working: 61 elements in about 22 s, one approval |

---

## 2. Folder map

```
D:\ai-revit\
├─ CLAUDE.md              Rules Claude follows in this folder (safety, units, showcase, Gemini)
├─ PROJECT_SUMMARY.md     This file
├─ render.py              Sends views to Gemini. Shows the cost; sends only with --go
├─ prompts\               Prompt text: render.txt, evening.txt, materials.txt
├─ views\                 Images exported from Revit (render inputs)
├─ renders\               Gemini results, plus inputs\ (padded copies) and log.csv (cost log)
├─ rooms.csv              Output of rooms.py
├─ day1\                  Day 1 course examples (views and renders)
├─ revit\                 Scripts that run INSIDE Revit (IronPython 2.7)
│   ├─ audit.py           Drawing-set health check (read-only)
│   ├─ standard.py        Office standard check (read-only)
│   ├─ rooms.py           Rooms to CSV (read-only)
│   ├─ export.py          3D views to PNG (read-only)
│   ├─ floorplan_layout.py   Traced plan data (mm)
│   ├─ build_floorplan.py    Builds the plan in ONE transaction (one Undo removes it all)
│   └─ showcase_lib.py       Showcase builder: step-by-step, build_all, progress, clear
└─ showcase\
    ├─ README.md          Showtime procedure (Claude follows this)
    ├─ identify.py        Matches a pasted image to a pre-traced plan
    └─ plans\plan01\      plan.png, layout.py, trace_check.png (approval record)
```

---

## 3. Porting to another desktop

### 3.1 Software to install

| Item | Notes |
|---|---|
| Autodesk Revit | Tested on **Revit 2027**. Other versions may need different family or type names. |
| pyRevit | **7.1.0 or later** (required by the connector). |
| Revit MCP connector | Use the same connector as on this PC. Once installed, Revit has an **MCP** tab with a **Bridge** panel: Connect, Disconnect, Privacy. |
| Claude desktop app (Code tab) or Claude Code CLI | Sign in with the course account. |
| Python 3.10+ | Needed for `showcase/identify.py` (needs Pillow: `pip install pillow`). |
| uv | Runs `render.py` and installs its packages automatically (`uv run render.py ...`). |
| Gemini API key | Only for renders. Set it as the Windows environment variable `GEMINI_API_KEY`, then open a new terminal. Never put it in a file or a chat. |

### 3.2 Copy the folder

Copy the whole `D:\ai-revit` folder to the new PC. **Keep the same path (`D:\ai-revit`) if you can.** Some scripts have it written in:

| File | Line to change if the path is different |
|---|---|
| `revit/showcase_lib.py` | `PLANS = r"D:\ai-revit\showcase\plans"` and the usage comments at the top |
| `revit/export.py` | `FOLDER = r"D:\ai-revit\views"` |
| `revit/rooms.py` | `PATH = r"D:\ai-revit\rooms.csv"` |
| `showcase/README.md` | The `exec(open(r"D:\ai-revit\..."))` commands |

`renders/` and `day1/` are examples. They can be left out to save space.

### 3.3 Connect the MCP server to Claude

Add the Revit connector to Claude Code on the new PC the same way it was added on this one: in the app's connector settings, or in the user's Claude settings file. Then:

1. Open Revit, then a project.
2. **MCP tab › Bridge › Connect.**
3. In Claude, open the folder `D:\ai-revit` and ask: *"Check that Revit is connected and tell me which model is open."*

### 3.4 Check that it works (about 10 minutes)

1. **Read test:** "List the levels." Nothing in the model changes.
2. **Matcher test:** `python showcase/identify.py showcase/plans/plan01/plan.png` should print `MATCH: plan01`.
3. **Build test:** open a **new blank project** (default template, levels L1 and L2). Paste `showcase/plans/plan01/plan.png` and ask for the showcase. Expect `ALL DONE: 61 steps`.
4. **Reset:** ask Claude to run `clear()`. It removes everything tagged SHOWCASE in one transaction.
5. **Render test (optional):** `uv run render.py --views views/Project1-3D.png` without `--go` shows the cost and sends nothing.

### 3.5 Things that may differ on a new PC

- **Type names:** the build uses these types: `Concrete 200mm/250mm/300mm`, `Generic - 200mm`, `Generic - 100mm`, `Interior - 114mm Partition`, `M_Storefront`, and the default metric door and window families (Single-Flush, Exterior-Single-Two_Lite, Casement-Double, Fixed). Another template or language pack may name them differently. A step that cannot find its type reports FAILED and the build carries on.
- **Permission prompts:** Claude asks before each Revit request. The showcase is designed to need **one** approval. To have fewer prompts, the *user* changes the permission settings. Claude never does that itself.

---

## 4. Safety rules (from CLAUDE.md)

These rules are part of the method and worth teaching as they are:

1. The model is a **training copy**: never save, synchronise or close it.
2. **Read-only by default.** Before any change, Claude lists old and new values and waits for **"go"**.
3. Each change is **one named transaction**, so one Undo reverses it.
4. If a Revit request **times out, don't repeat it.** Check what happened first.
5. Areas in **m²**, lengths in **mm**. Claude says which numbers came from the model and which are estimates.
6. Never edit pyRevit, the connector or other program files.
7. Gemini: always show the **image count and cost first**, never handle the API key, and stop if Google rejects a request.
8. Showcase: plans in `showcase/plans` are pre-approved, so pasting one is the "go". Any other plan goes through the normal list-and-wait rule.

---

## 5. How the floor-plan-to-model pipeline works

1. **Read the scale** from the dimension strings (plan01: 15.43 mm per pixel).
2. **Trace** every wall as a centre line with a type, plus doors, windows and openings by position along their wall, and the floor outline. Save it as `layout.py` in mm.
3. **Check the trace:** draw it over the original image (`trace_check.png`). The architect approves it. This step is the quality gate.
4. **Build** through the Revit API (all lengths converted from mm to feet):
   - `Wall.Create` for walls and the curtain wall
   - `NewFamilyInstance` for doors and windows hosted in a wall, with the sill height set
   - `NewOpening` for openings
   - `Floor.Create` for the slab
5. **Tag** every element in Comments (`SHOWCASE plan01 W05 ...`), so it can be found, skipped if it is already there, or removed.
6. **Handle warnings quietly.** A failure handler dismisses warnings and rolls back errors without opening a dialog. An open dialog freezes the connection.

**Showcase variant:** `build_all()` runs each element in its own named transaction and redraws the view after each one with a 0.3 s pause. It stops itself after 45 s with `CONTINUE FROM n`, to avoid a time-out.

---

## 6. Lessons learned (good teaching moments)

| Problem | Cause | Fix |
|---|---|---|
| The whole build rolled back | Door families cannot be cut into 100 mm walls ("Profile sketch is empty") | Use a 114 mm partition for walls that hold doors. The architect approved this. |
| Revit froze after an error | An error dialog was waiting for a click and blocked the connector | Failure handler with quiet rollback. The user restarted Revit; nothing was retried blindly. |
| `render.py`: "No module named google" | Run with plain `python`, so its packages were missing | Always `uv run render.py`. |
| Google error "image/png not supported in v1" | API version mismatch (Dec 2026) | Rule: show the error and stop; never change the script to get around it. Later runs worked. |
| Connector disconnected | Bridge dropped | MCP › Bridge › Connect, then ask again. |
| Too many "Yes" clicks during the demo | One request per element | One request for the whole build (`build_all`), with Revit redrawing as it goes. |
| Exported 3D view was tiny | Level lines widen the frame | Crop the export before rendering. |

---

## 7. Suggested CET course outline

**Audience:** architects, BIM coordinators and designers with Revit experience. No coding needed.
**Format:** 2 days of 7 hours each (estimate), hands-on, one PC per learner with Revit, pyRevit, the connector and Claude installed.

### Day 1: Talk to your model

| Module | Content | Hands-on | Outcome |
|---|---|---|---|
| 1. Setup and rules (1 h) | What Claude Code and the MCP connector are; CLAUDE.md as the "office rules" for the AI | Connect, ask which model is open | Learners can connect safely |
| 2. Ask the model (1.5 h) | Read-only questions, units, model facts versus estimates | Levels, rooms to Excel (`rooms.py`) | Learners can query a model in plain English |
| 3. Model QA (1.5 h) | Health check and office standard check | Run `audit.py` and `standard.py` on a sample model; discuss the findings | Learners can produce a QA report |
| 4. AI renders (2 h) | Export views, write prompts, check cost first, review results | Export, then estimate, then `--go`; compare by eye for moved or missing elements | Learners can produce a client-ready visual and judge whether it is faithful |
| Wrap-up (1 h) | Data privacy, cost control, what to check | Q&A | |

### Day 2: Let the AI build

| Module | Content | Hands-on | Outcome |
|---|---|---|---|
| 5. Changing a model safely (1.5 h) | List-and-wait-for-go, named transactions, Undo, time-outs | A small approved change, then undo it | Learners can control AI changes |
| 6. Floor plan to model (2.5 h) | Scale, trace, check overlay, approve, build | Build plan01 from the image; inspect the result; fix one issue | Learners understand the pipeline and its limits |
| 7. Live showcase (1 h) | Pre-baked plans, one-approval build, reset | Run the showcase, then `clear()` | Learners can run a client demo |
| 8. Limits and professional judgement (1 h) | What the AI got wrong (door swings, wall types, warnings), liability, checking duty | Group critique of the built model | Learners know where human review is required |
| Assessment (1 h) | Practical task | Query, QA, render and short reflection | |

### Assessment idea
Each learner, on a sample model: (1) produces a room schedule CSV, (2) runs a QA check and explains two findings, (3) produces one render with its cost logged, and (4) writes a short note on what the AI did and what they checked themselves.

---

## 8. Costs and timings (measured on this project)

| Item | Value | Source |
|---|---|---|
| Gemini 2K render | about US$0.053 each | `render.py` price table (an estimate, not a bill) |
| Tracing a new plan | 10–20 min | Observed |
| Showcase build, plan01 | 61 elements in 22 s | Measured |
| plan01 contents | 1 floor, 39 walls, 1 curtain wall, 9 doors, 9 windows, 2 openings | From the model |

---

## 9. Known gaps / next steps

- Door **swing directions** were not checked against the plan.
- Only **one** showcase plan (plan01) so far. Add more before a public demo; each needs its trace approved.
- Rooms, ceilings, furniture and roofs are not built; only the shell, openings and slab.
- Scripts assume Revit's default metric template type names (see 3.5).

---

## 10. Glossary

- **Claude Code:** Anthropic's AI assistant that can run tools on your PC.
- **MCP (Model Context Protocol):** the standard that lets Claude use outside tools such as Revit.
- **pyRevit:** a free Revit add-in that runs Python scripts inside Revit.
- **Transaction:** one named change in Revit; one Undo reverses it.
- **CLAUDE.md:** a plain-text rule file Claude reads in a folder before it starts working.
- **Showcase:** a pre-approved plan that is built live for an audience.
