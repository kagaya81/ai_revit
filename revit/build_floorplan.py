# Builds the traced floor plan (floorplan_layout.py) in the open Revit model.
# Everything goes into ONE transaction: "Build floor plan from image".
# One Undo in Revit removes it all. Nothing is saved.
# IronPython 2.7 compatible. Layout data is pasted above this code before running.
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Structure import StructuralType
from System.Collections.Generic import List

doc = __revit__.ActiveUIDocument.Document
MM = 1.0 / 304.8


def pt(x, y, z=0.0):
    # plan mm (Y measured down the drawing) -> Revit feet (Y up)
    return XYZ(x * MM, -y * MM, z * MM)


class SwallowWarnings(IFailuresPreprocessor):
    def PreprocessFailures(self, fa):
        err = False
        for f in fa.GetFailureMessages():
            if f.GetSeverity() == FailureSeverity.Warning:
                WARN.append(f.GetDescriptionText())
                fa.DeleteWarning(f)
            else:
                ERR.append("Revit error: " + f.GetDescriptionText())
                err = True
        # On any error, cancel quietly instead of opening a dialog (a dialog froze Revit before)
        return FailureProcessingResult.ProceedWithRollBack if err else FailureProcessingResult.Continue


WARN = []
ERR = []
level = [l for l in FilteredElementCollector(doc).OfClass(Level) if l.Name == "L1"][0]

wtypes = {}
for wt in FilteredElementCollector(doc).OfClass(WallType):
    wtypes[Element.Name.GetValue(wt)] = wt


def symbol(fam, typ):
    for s in FilteredElementCollector(doc).OfClass(FamilySymbol):
        if s.Family.Name == fam and Element.Name.GetValue(s) == typ:
            return s
    raise Exception("Type not found: %s : %s" % (fam, typ))


t = Transaction(doc, "Build floor plan from image")
opts = t.GetFailureHandlingOptions()
opts.SetFailuresPreprocessor(SwallowWarnings())
opts.SetClearAfterRollback(True)
opts.SetForcedModalHandling(False)
t.SetFailureHandlingOptions(opts)
t.Start()

made = {"walls": 0, "curtain": 0, "doors": 0, "windows": 0, "openings": 0, "floor": 0}
walls = {}
geo = {}
for (wid, tname, x1, y1, x2, y2, h, note) in WALLS + CURTAIN:
    try:
        line = Line.CreateBound(pt(x1, y1), pt(x2, y2))
        w = Wall.Create(doc, line, wtypes[tname].Id, level.Id, (h or H) * MM, 0.0, False, False)
        w.LookupParameter("Comments").Set("%s %s" % (wid, note))
        walls[wid] = w
        geo[wid] = (x1, y1, x2, y2)
        made["curtain" if wid.startswith("CW") else "walls"] += 1
    except Exception as e:
        ERR.append("%s: %s" % (wid, e))

doc.Regenerate()


def host_point(wid, pos):
    x1, y1, x2, y2 = geo[wid]
    if x1 == x2:
        return pt(x1, pos)
    return pt(pos, y1)


for kind, items in (("doors", DOORS), ("windows", WINDOWS)):
    for (oid, wid, fam, typ, pos, sill, note) in items:
        try:
            s = symbol(fam, typ)
            if not s.IsActive:
                s.Activate()
                doc.Regenerate()
            fi = doc.Create.NewFamilyInstance(host_point(wid, pos), s, walls[wid], level, StructuralType.NonStructural)
            if kind == "windows":
                fi.get_Parameter(BuiltInParameter.INSTANCE_SILL_HEIGHT_PARAM).Set(sill * MM)
            fi.LookupParameter("Comments").Set("%s %s" % (oid, note))
            made[kind] += 1
        except Exception as e:
            ERR.append("%s: %s" % (oid, e))

for (oid, wid, a, b, oh, note) in OPENINGS:
    try:
        x1, y1, x2, y2 = geo[wid]
        if x1 == x2:
            p1, p2 = pt(x1, a, 0), pt(x1, b, oh)
        else:
            p1, p2 = pt(a, y1, 0), pt(b, y1, oh)
        doc.Create.NewOpening(walls[wid], p1, p2)
        made["openings"] += 1
    except Exception as e:
        ERR.append("%s: %s" % (oid, e))

try:
    ftype = [f for f in FilteredElementCollector(doc).OfClass(FloorType) if Element.Name.GetValue(f) == "Concrete 150mm"][0]
    loop = CurveLoop()
    n = len(FLOOR)
    for i in range(n):
        loop.Append(Line.CreateBound(pt(*FLOOR[i]), pt(*FLOOR[(i + 1) % n])))
    if hasattr(Floor, "Create"):  # Revit 2022 and later
        loops = List[CurveLoop]()
        loops.Add(loop)
        fl = Floor.Create(doc, loops, ftype.Id, level.Id)
    else:  # Revit 2021 and earlier
        ca = CurveArray()
        for c in loop:
            ca.Append(c)
        fl = doc.Create.NewFloor(ca, ftype, level, False)
    fl.LookupParameter("Comments").Set("Floor slab from floor plan image")
    made["floor"] += 1
except Exception as e:
    ERR.append("Floor: %s" % e)

status = t.Commit()

print("Transaction: %s" % status)
print("Created: %s" % made)
print("Errors (%d):" % len(ERR))
for e in ERR:
    print("  " + e)
print("Warnings removed automatically (%d):" % len(WARN))
for w in sorted(set(WARN)):
    print("  %dx %s" % (WARN.count(w), w))
