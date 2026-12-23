# Writes every placed room to a CSV that Excel opens. Reads the model, changes nothing.
import codecs

PATH = r"D:\ai-revit\rooms.csv"

def cell(v):
    return u'"{}"'.format((v or u"").replace(u'"', u'""'))

def text(room, bip):
    p = room.get_Parameter(bip)
    return p.AsString() if p else u""

rows, total = [], 0.0
for r in DB.FilteredElementCollector(doc).OfCategory(
        DB.BuiltInCategory.OST_Rooms).WhereElementIsNotElementType():
    if r.Location is None or r.Area == 0:
        continue
    m2 = r.Area * 0.09290304            # Revit stores square feet internally
    total += m2
    rows.append([r.Level.Name, text(r, DB.BuiltInParameter.ROOM_NUMBER),
                 text(r, DB.BuiltInParameter.ROOM_NAME),
                 text(r, DB.BuiltInParameter.ROOM_DEPARTMENT), u"{:.2f}".format(m2)])

rows.sort()
with codecs.open(PATH, "w", "utf-8-sig") as f:
    f.write(u"Level,Number,Name,Department,Area m2\r\n")
    for row in rows:
        f.write(u",".join([cell(v) for v in row]) + u"\r\n")
print("{} rooms, {:.2f} m2 in total, saved to {}".format(len(rows), total, PATH))
