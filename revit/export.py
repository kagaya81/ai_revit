# Exports 3D views as PNG, about 2000 px wide. Reads the model, changes nothing.
import os
from System.Collections.Generic import List

FOLDER = r"D:\ai-revit\views"
NAMES = ["From Parking Area", "Building Courtyard", "03 - Floor Public - Night Rendering"]          # e.g. ["Street View", "Courtyard"]; empty = list the 3D views only

views = [v for v in DB.FilteredElementCollector(doc).OfClass(DB.View3D)
         if not v.IsTemplate]
if not NAMES:
    for v in views:
        print(v.Name)
else:
    if not os.path.isdir(FOLDER):
        os.makedirs(FOLDER)
    for v in views:
        if v.Name not in NAMES:
            continue
        before = set(os.listdir(FOLDER))
        ids = List[DB.ElementId]()
        ids.Add(v.Id)
        opt = DB.ImageExportOptions()
        opt.ExportRange = DB.ExportRange.SetOfViews
        opt.SetViewsAndSheets(ids)
        opt.FilePath = os.path.join(FOLDER, "export")
        opt.HLRandWFViewsFileType = DB.ImageFileType.PNG
        opt.ShadowViewsFileType = DB.ImageFileType.PNG
        opt.ImageResolution = DB.ImageResolution.DPI_150
        opt.ZoomType = DB.ZoomFitType.FitToPage
        opt.FitDirection = DB.FitDirectionType.Horizontal
        opt.PixelSize = 2000
        doc.ExportImage(opt)
        safe = "".join([c if c.isalnum() else "-" for c in v.Name]).strip("-")
        for f in set(os.listdir(FOLDER)) - before:
            target = os.path.join(FOLDER, safe + ".png")
            if os.path.exists(target):
                os.remove(target)
            os.rename(os.path.join(FOLDER, f), target)
            print("Saved " + target)
