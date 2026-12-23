# Showcase: build a pre-traced floor plan in Revit, one element at a time

## Library
Each folder in `showcase/plans/` is one pre-traced, approved plan:
- `plan.png`: the floor plan image as it will be pasted
- `layout.py`: every wall, door, window, opening and the floor, in mm
- `trace_check.png`: the tracing drawn over the plan (the approval record)

| Plan | Description | Steps |
|---|---|---|
| plan01 | 4-bedroom apartment with balcony, yard and household shelter | 61 |

## Before the audience arrives (presenter)
1. Open Revit with a new blank project from the usual template (levels L1 and L2).
2. MCP tab > Bridge > Connect.
3. Open the {3D} view and set the visual style to Shaded or Realistic.
4. Practise once, then reset with clear() (see below).

## Showtime procedure (Claude)
When a floor plan image is pasted and the showcase is asked for:
1. Find the plan: `python showcase/identify.py "<path of the pasted image>"`.
   - `MATCH: planXX` means use that plan.
   - `NO CLEAR MATCH` means compare by eye with each `plans/*/plan.png`. If it is not one of
     them, say so: a new plan needs tracing in advance (10-20 minutes) and is not built live.
2. Reset and build in ONE `execute_revit_code` call (one approval only):
   `exec(open(r"D:\ai-revit\revit\showcase_lib.py").read()); clear(); build_all("plan01")`
   Revit redraws after each element with a 0.3 s pause, so the audience watches it grow.
   The practice run built 58 elements in 25 s; the whole plan takes about 27 s.
   Keep chat to a few words.
3. If the result ends with `CONTINUE FROM n` (a run longer than 45 s stops itself to avoid a
   time-out), send one more call: `...; build_all("plan01", start=n)`.
   If a call times out, do not repeat it. Run `progress("plan01")`, then continue from
   the first missing step. A step already built is skipped, never doubled.
4. If a step says FAILED, the build carries on; report the failures at the end.
5. At the end: say how many elements were built and that nothing was saved.

## Reset between demos
`exec(open(r"D:\ai-revit\revit\showcase_lib.py").read()); clear()`
This removes everything tagged SHOWCASE in one transaction ("Showcase: clear model").

## Undo
Each step is its own named transaction, e.g. "Showcase plan01 07/61: W05 Bed 2 window wall",
so one Undo removes one element. clear() removes the lot in one go.

## Adding a plan (before the show, not live)
Trace it as for plan01: dimensions, walls, doors, windows, openings, floor outline. Save it as
`plans/planNN/` with the three files, show `trace_check.png` to the presenter, and add it to
the table above once it is approved. List the steps without building:
`exec(open(r"D:\ai-revit\revit\showcase_lib.py").read()); plan_steps("planNN")`
