# Drawing-set health check. Reads the model, changes nothing.
def collect(cls):
    return list(DB.FilteredElementCollector(doc).OfClass(cls).WhereElementIsNotElementType())

def report(title, rows):
    print("\n{} ({})".format(title, len(rows)))
    for r in rows[:15]:
        print("  - " + r)
    if len(rows) > 15:
        print("  ... and {} more".format(len(rows) - 15))

# 1. Warnings, grouped
groups = {}
for w in doc.GetWarnings():
    text = w.GetDescriptionText()
    groups[text] = groups.get(text, 0) + 1
report("Types of Revit warning", ["{} x {}".format(n, t) for t, n in
       sorted(groups.items(), key=lambda g: -g[1])])

# 2. Rooms that are not placed or not enclosed
bad = []
for r in DB.FilteredElementCollector(doc).OfCategory(
        DB.BuiltInCategory.OST_Rooms).WhereElementIsNotElementType():
    number = r.get_Parameter(DB.BuiltInParameter.ROOM_NUMBER).AsString()
    name = r.get_Parameter(DB.BuiltInParameter.ROOM_NAME).AsString()
    if r.Location is None:
        bad.append("{} {}: not placed [id {}]".format(number, name, r.Id))
    elif r.Area == 0:
        bad.append("{} {}: not enclosed or redundant [id {}]".format(number, name, r.Id))
report("Problem rooms", bad)

# 3. Drawing views that are on no sheet
on_sheet = set()
for s in collect(DB.ViewSheet):
    for i in s.GetAllPlacedViews():
        on_sheet.add(str(i))
kinds = ["FloorPlan", "CeilingPlan", "Section", "Elevation", "Detail", "DraftingView", "ThreeD"]
report("Views not on a sheet", ["{}: {}".format(v.ViewType, v.Name) for v in collect(DB.View)
       if not v.IsTemplate and str(v.ViewType) in kinds and str(v.Id) not in on_sheet])

# 4. Dimensions with typed-over values
typed = []
for d in collect(DB.Dimension):
    try:
        for p in (list(d.Segments) if d.NumberOfSegments > 0 else [d]):
            if p.ValueOverride:
                view = doc.GetElement(d.OwnerViewId)
                typed.append("'{}' really {} in view {} [id {}]".format(
                    p.ValueOverride, p.ValueString, view.Name if view else "none", d.Id))
    except Exception:
        pass        # some special dimension types have no value to read
report("Typed-over dimensions", typed)
