# Office standard check. Reads the model, changes nothing.
SHEET_PREFIX = "A-"
GROUND_FLOOR = "01 - Entry Level"       # the level this check treats as the ground floor

def collect(cls):
    return list(DB.FilteredElementCollector(doc).OfClass(cls).WhereElementIsNotElementType())

def collect_category(cat):
    return list(DB.FilteredElementCollector(doc).OfCategory(cat).WhereElementIsNotElementType())

def text(element, bip):
    p = element.get_Parameter(bip)
    return (p.AsString() or "").strip() if p else ""

def show(rows):
    for r in rows[:15]:
        print("  - " + r)
    if len(rows) > 15:
        print("  ... and {} more".format(len(rows) - 15))

def report(title, total, failed, unchecked=None):
    unchecked = unchecked or []
    print("\n" + title)
    if total == 0:
        print("  Nothing of this kind in the model, so nothing to pass or fail")
        return
    print("  pass {}, fail {}, cannot be checked {}".format(
        total - len(failed) - len(unchecked), len(failed), len(unchecked)))
    show(failed)
    if unchecked:
        print("  Cannot be checked:")
        show(unchecked)

# 1. Every sheet number starts with the office prefix
sheets = collect(DB.ViewSheet)
report("1. Sheet numbers start with '{}'".format(SHEET_PREFIX), len(sheets),
       ["{} {} [id {}]".format(s.SheetNumber, s.Name, s.Id) for s in sheets
        if not s.SheetNumber.startswith(SHEET_PREFIX)])

# 2. Every room has a name, a number and an area
rooms = collect_category(DB.BuiltInCategory.OST_Rooms)
bad = []
for r in rooms:
    number = text(r, DB.BuiltInParameter.ROOM_NUMBER)
    name = text(r, DB.BuiltInParameter.ROOM_NAME)
    missing = []
    if not name:
        missing.append("name")
    if not number:
        missing.append("number")
    if r.Area == 0:
        missing.append("area")
    if missing:
        bad.append("{} {}: no {} [id {}]".format(number, name, ", ".join(missing), r.Id))
report("2. Rooms have a name, a number and an area", len(rooms), bad)

# 3. Every door on the ground floor has a fire rating filled in
def fire_ratings(door):
    found = []                          # looks on the door itself, then on its type
    for e in [door, doc.GetElement(door.GetTypeId())]:
        if e:
            p = e.get_Parameter(DB.BuiltInParameter.DOOR_FIRE_RATING)
            found += ([p] if p else []) + list(e.GetParameters("Fire Rating"))
    return [(p.AsString() or p.AsValueString() or "").strip() for p in found]

title = "3. Doors on '{}' have a fire rating".format(GROUND_FLOOR)
if GROUND_FLOOR not in [l.Name for l in collect(DB.Level)]:
    print("\n{}\n  Cannot be checked: there is no level with that name".format(title))
else:
    total, bad, unknown = 0, [], []
    for d in collect_category(DB.BuiltInCategory.OST_Doors):
        level = doc.GetElement(d.LevelId)
        label = "door {}, {} [id {}]".format(
            text(d, DB.BuiltInParameter.ALL_MODEL_MARK) or "(no mark)", d.Name, d.Id)
        if level is None:
            total += 1
            unknown.append(label + ": Revit gives no level for it")
        elif level.Name == GROUND_FLOOR:
            total += 1
            values = fire_ratings(d)
            if not values:
                unknown.append(label + ": has no Fire Rating field")
            elif not any(values):
                bad.append(label)
    report(title, total, bad, unknown)

# 4. CAD files are linked, not imported
cad = collect(DB.ImportInstance)
bad = []
for c in cad:
    if not c.IsLinked:
        view = doc.GetElement(c.OwnerViewId)
        bad.append("{} in {} [id {}]".format(c.Category.Name if c.Category else "unnamed import",
                   "view " + view.Name if view else "the whole model", c.Id))
report("4. CAD files are linked, not imported", len(cad), bad)
print("  Cannot be checked here: CAD imported inside loaded families")
