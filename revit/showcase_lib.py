# Showcase helper: builds a pre-traced floor plan in Revit ONE ELEMENT PER CALL.
# Runs inside Revit (IronPython 2.7) through the connector's execute_revit_code:
#
#   exec(open(r"D:\ai-revit\revit\showcase_lib.py").read()); clear(); build_all("plan01")   <- the show: ONE request
#   exec(open(r"D:\ai-revit\revit\showcase_lib.py").read()); step("plan01", 1)           <- a single step
#   exec(open(r"D:\ai-revit\revit\showcase_lib.py").read()); progress("plan01")
#   exec(open(r"D:\ai-revit\revit\showcase_lib.py").read()); clear()
#
# Each step is its own named transaction ("Showcase plan01 07/61: W05 Bed 2 window wall"),
# so one Undo removes one element. clear() removes everything the showcase built,
# in one transaction. Every element is tagged in Comments with "SHOWCASE <plan> <id>".
# A step that already exists is skipped, so repeating a step never doubles anything.
# Nothing is ever saved.
import os
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Structure import StructuralType
from System.Collections.Generic import List

PLANS = r"D:\ai-revit\showcase\plans"
TAG = "SHOWCASE"
_doc = __revit__.ActiveUIDocument.Document
_uidoc = __revit__.ActiveUIDocument
_MM = 1.0 / 304.8


def _pt(x, y, z=0.0):
    return XYZ(x * _MM, -y * _MM, z * _MM)


def _load(plan):
    L = {}
    exec(open(os.path.join(PLANS, plan, "layout.py")).read(), L)
    return L


def _steps(L):
    """Build order, like a site: slab, structure, window walls, partitions, railings, glass, doors, windows, openings."""
    walls = L["WALLS"]
    order = []
    order.append(("floor", "FLOOR", "Floor slab"))
    groups = [
        [w for w in walls if w[1].startswith("Concrete") and w[6] is None],
        [w for w in walls if w[1] == "Generic - 200mm" and w[6] is None],
        [w for w in walls if w[1] not in ("Generic - 200mm",) and not w[1].startswith("Concrete") and w[6] is None],
        [w for w in walls if w[6] is not None],
    ]
    for g in groups:
        for w in g:
            order.append(("wall", w[0], w[7]))
    for c in L.get("CURTAIN", []):
        order.append(("curtain", c[0], c[7]))
    for d in L.get("DOORS", []):
        order.append(("door", d[0], d[6] + " door"))
    for n in L.get("WINDOWS", []):
        order.append(("window", n[0], n[6] + " window"))
    for o in L.get("OPENINGS", []):
        order.append(("opening", o[0], o[5]))
    return order


def _tagged(prefix):
    out = []
    cats = List[BuiltInCategory]()
    for c in (BuiltInCategory.OST_Walls, BuiltInCategory.OST_Doors, BuiltInCategory.OST_Windows, BuiltInCategory.OST_Floors):
        cats.Add(c)
    for e in FilteredElementCollector(_doc).WherePasses(ElementMulticategoryFilter(cats)).WhereElementIsNotElementType():
        p = e.LookupParameter("Comments")
        if p is not None and p.HasValue:
            s = p.AsString()
            if s and s.startswith(prefix):
                out.append(e)
    return out


def _find(plan, oid):
    found = _tagged("%s %s %s " % (TAG, plan, oid))
    return found[0] if found else None


class _Quiet(IFailuresPreprocessor):
    def PreprocessFailures(self, fa):
        err = False
        for f in fa.GetFailureMessages():
            if f.GetSeverity() == FailureSeverity.Warning:
                fa.DeleteWarning(f)
            else:
                _ERR.append(f.GetDescriptionText())
                err = True
        return FailureProcessingResult.ProceedWithRollBack if err else FailureProcessingResult.Continue


_ERR = []


def _transaction(name):
    t = Transaction(_doc, name)
    o = t.GetFailureHandlingOptions()
    o.SetFailuresPreprocessor(_Quiet())
    o.SetClearAfterRollback(True)
    o.SetForcedModalHandling(False)
    t.SetFailureHandlingOptions(o)
    return t


def _level():
    return [l for l in FilteredElementCollector(_doc).OfClass(Level) if l.Name == "L1"][0]


def _by_name(cls, name):
    for e in FilteredElementCollector(_doc).OfClass(cls):
        if Element.Name.GetValue(e) == name:
            return e
    raise Exception("Type not found: " + name)


def _symbol(fam, typ):
    for s in FilteredElementCollector(_doc).OfClass(FamilySymbol):
        if s.Family.Name == fam and Element.Name.GetValue(s) == typ:
            return s
    raise Exception("Type not found: %s : %s" % (fam, typ))


def _rec(L, key, oid):
    for r in L[key]:
        if r[0] == oid:
            return r


def _host_point(w, pos):
    x1, y1, x2, y2 = w[2], w[3], w[4], w[5]
    return _pt(x1, pos) if x1 == x2 else _pt(pos, y1)


def step(plan, i):
    L = _load(plan)
    order = _steps(L)
    n = len(order)
    if i < 1 or i > n:
        print("No step %d. %s has %d steps." % (i, plan, n))
        return
    kind, oid, note = order[i - 1]
    tag = "%s %s %s %s" % (TAG, plan, oid, note)
    head = "Step %d/%d: %s %s" % (i, n, oid, note)
    nxt = ("NEXT %d" % (i + 1)) if i < n else "DONE"

    if kind != "opening" and _find(plan, oid) is not None:
        print("%s - already built, skipped. %s" % (head, nxt))
        return

    level = _level()
    H = L.get("H", 3000.0)
    del _ERR[:]
    t = _transaction("Showcase %s %02d/%d: %s %s" % (plan, i, n, oid, note))
    t.Start()
    try:
        if kind in ("wall", "curtain"):
            r = _rec(L, "WALLS" if kind == "wall" else "CURTAIN", oid)
            line = Line.CreateBound(_pt(r[2], r[3]), _pt(r[4], r[5]))
            e = Wall.Create(_doc, line, _by_name(WallType, r[1]).Id, level.Id, (r[6] or H) * _MM, 0.0, False, False)
            e.LookupParameter("Comments").Set(tag)
        elif kind in ("door", "window"):
            r = _rec(L, "DOORS" if kind == "door" else "WINDOWS", oid)
            host = _find(plan, r[1])
            if host is None:
                raise Exception("host wall %s is not built yet" % r[1])
            s = _symbol(r[2], r[3])
            if not s.IsActive:
                s.Activate()
                _doc.Regenerate()
            e = _doc.Create.NewFamilyInstance(_host_point(_rec(L, "WALLS", r[1]), r[4]), s, host, level, StructuralType.NonStructural)
            if kind == "window":
                e.get_Parameter(BuiltInParameter.INSTANCE_SILL_HEIGHT_PARAM).Set(r[5] * _MM)
            e.LookupParameter("Comments").Set(tag)
        elif kind == "opening":
            r = _rec(L, "OPENINGS", oid)
            host = _find(plan, r[1])
            if host is None:
                raise Exception("host wall %s is not built yet" % r[1])
            w = _rec(L, "WALLS", r[1])
            if w[2] == w[4]:
                p1, p2 = _pt(w[2], r[2], 0), _pt(w[2], r[3], r[4])
            else:
                p1, p2 = _pt(r[2], w[3], 0), _pt(r[3], w[3], r[4])
            for op in FilteredElementCollector(_doc).OfClass(Opening):
                if op.Host is not None and op.Host.Id == host.Id:
                    t.RollBack()
                    print("%s - already built, skipped. %s" % (head, nxt))
                    return
            _doc.Create.NewOpening(host, p1, p2)
        elif kind == "floor":
            pts = L["FLOOR"]
            loop = CurveLoop()
            for k in range(len(pts)):
                loop.Append(Line.CreateBound(_pt(*pts[k]), _pt(*pts[(k + 1) % len(pts)])))
            loops = List[CurveLoop]()
            loops.Add(loop)
            e = Floor.Create(_doc, loops, _by_name(FloorType, L.get("FLOOR_TYPE", "Concrete 150mm")).Id, level.Id)
            e.LookupParameter("Comments").Set(tag)
        status = t.Commit()
    except Exception as ex:
        if t.HasStarted() and not t.HasEnded():
            t.RollBack()
        print("%s - FAILED, nothing added: %s. %s" % (head, ex, nxt))
        return
    if status != TransactionStatus.Committed:
        print("%s - FAILED, Revit cancelled it: %s. %s" % (head, "; ".join(_ERR), nxt))
        return
    try:
        _uidoc.RefreshActiveView()
    except Exception:
        pass
    print("%s - built. %s" % (head, nxt))


def build_all(plan, start=1, pause=0.3, max_seconds=45):
    """Build every step in ONE request. Revit redraws after each element and pauses,
    so the audience sees the model grow. Stops early (and says where to continue)
    if it runs longer than max_seconds, to stay clear of the connector's time limit."""
    import time
    from System.Threading import Thread
    n = len(_steps(_load(plan)))
    t0 = time.time()
    i = start
    while i <= n:
        step(plan, i)
        i += 1
        if i <= n and time.time() - t0 > max_seconds:
            print("PAUSED for time after %.0f s. CONTINUE FROM %d" % (time.time() - t0, i))
            return
        if pause:
            Thread.Sleep(int(pause * 1000))
    print("ALL DONE: %d steps in %.0f s" % (n - start + 1, time.time() - t0))


def progress(plan):
    """Which steps are already in the model (to resume after a timeout)."""
    L = _load(plan)
    order = _steps(L)
    done = [k + 1 for k, (kind, oid, note) in enumerate(order) if kind != "opening" and _find(plan, oid) is not None]
    todo = [k + 1 for k, (kind, oid, note) in enumerate(order) if kind != "opening" and (k + 1) not in done]
    print("%s: %d steps. Built: %d. First missing step: %s" % (plan, len(order), len(done), todo[0] if todo else "none (openings not tracked)"))


def plan_steps(plan):
    """List the steps without building anything."""
    for k, (kind, oid, note) in enumerate(_steps(_load(plan))):
        print("%02d %-8s %-4s %s" % (k + 1, kind, oid, note))


def clear():
    """Remove everything the showcase built, in ONE transaction."""
    items = _tagged(TAG + " ")
    if not items:
        print("Nothing to clear.")
        return
    ids = List[ElementId]()
    for e in items:
        ids.Add(e.Id)
    del _ERR[:]
    t = _transaction("Showcase: clear model")
    t.Start()
    _doc.Delete(ids)
    print("Clear: %s, %d tagged elements removed (hosted doors, windows and openings go with their walls)" % (t.Commit(), len(items)))
    try:
        _uidoc.RefreshActiveView()
    except Exception:
        pass
