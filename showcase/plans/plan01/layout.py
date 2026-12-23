NAME = "4-bedroom apartment with balcony, yard and household shelter"
# Traced layout of the floor plan. All values in mm.
# X measured from the outer face of the left (master bedroom) wall, to the right.
# Y measured DOWN the drawing from the balcony's outer edge (Revit Y = -Y).
# Scale read from the dimension strings: 15.43 mm per image pixel.
S = 15.43
X0_PX, Y0_PX = 87.5, 40.0

C200 = "Concrete 200mm"
C250 = "Concrete 250mm"
C300 = "Concrete 300mm"
G200 = "Generic - 200mm"
G100 = "Generic - 100mm"
P114 = "Interior - 114mm Partition"  # door-hosting partitions (doors fail in 100 mm walls)

H = 3000.0  # proposed wall height, mm

# (id, type, x1, y1, x2, y2, height or None=H, note)
WALLS = [
    ("W01", C200, 100, 1150, 100, 7950, None, "Left external wall"),
    ("W02", G200, 200, 1750, 3000, 1750, None, "Master bedroom window wall"),
    ("W03", C200, 3100, 800, 3100, 2800, None, "Master / Bed 2 structural wall"),
    ("W04", P114, 3150, 2800, 3150, 5900, None, "Master / Bed 2 partition + master door"),
    ("W05", G200, 3200, 1450, 5700, 1450, None, "Bed 2 window wall"),
    ("W06", C200, 5800, 800, 5800, 2800, None, "Bed 2 / Bed 3 structural wall"),
    ("W07", G100, 5850, 2800, 5850, 4800, None, "Bed 2 / Bed 3 partition"),
    ("W08", G200, 5900, 1450, 8400, 1450, None, "Bed 3 window wall"),
    ("W09", C300, 8550, 800, 8550, 2200, None, "Column beside Bed 3 / balcony"),
    ("W10", G100, 8450, 2200, 8450, 4800, None, "Bed 3 / living partition"),
    ("W11", P114, 3150, 4800, 8450, 4800, None, "Corridor north wall (Bed 2, Bed 3 doors)"),
    ("W12", P114, 200, 5900, 11050, 5900, None, "Corridor south wall (baths, Bed 4, kitchen)"),
    ("W13", C200, 3100, 5900, 3100, 9250, None, "Master bath / Bed 4 wall"),
    ("W14", C200, 5800, 5900, 5800, 9250, None, "Bed 4 / Bath 2 wall"),
    ("W15", G200, 3200, 9250, 5700, 9250, None, "Bed 4 window wall"),
    ("W16", G200, 200, 7850, 3000, 7850, None, "Master bath external wall"),
    ("W17", G200, 5900, 7850, 8410, 7850, None, "Bath 2 external wall"),
    ("W18", G100, 200, 7250, 1150, 7250, None, "Master bath shaft - top"),
    ("W19", G100, 1150, 7250, 1150, 7800, None, "Master bath shaft - side"),
    ("W20", G100, 7560, 5900, 7560, 6850, None, "DB/ST store - side"),
    ("W21", G100, 7560, 6150, 8410, 6150, None, "DB/ST store - divider"),
    ("W22", G100, 7560, 6700, 8410, 6700, None, "DB/ST store - bottom"),
    ("W23", C200, 8510, 5900, 8510, 9180, None, "Kitchen west wall"),
    ("W24", G100, 8510, 9130, 9160, 9130, None, "Kitchen / AC ledge wall"),
    ("W25", G100, 9160, 9130, 9160, 10230, None, "Yard window wall"),
    ("W26", P114, 9160, 10230, 11100, 10230, None, "Yard / WC wall"),
    ("W27", G100, 9565, 10230, 9565, 11150, None, "WC west wall"),
    ("W28", G200, 9520, 11150, 12950, 11150, None, "WC + household shelter south wall"),
    ("W29", C250, 11240, 8850, 11240, 11150, None, "Household shelter west wall"),
    ("W30", C250, 12835, 8850, 12835, 11150, None, "Household shelter east wall"),
    ("W31", C250, 11100, 8850, 14370, 8850, None, "Dining / shelter / lobby south wall"),
    ("W32", G100, 11050, 5900, 11050, 8850, None, "Kitchen east partition (sliding glass)"),
    ("W33", C200, 13900, 0, 13900, 8850, None, "Right external wall (main door, living window)"),
    ("W34", C200, 13900, 7180, 14370, 7180, None, "Entrance lobby - north"),
    ("W35", C200, 14370, 7180, 14370, 8850, None, "Entrance lobby - east"),
    ("W36", G100, 8650, 1550, 9050, 1550, None, "Shaft beside balcony - top"),
    ("W37", G100, 9050, 1550, 9050, 2200, None, "Shaft beside balcony - side"),
    ("W38", G100, 8600, 100, 13850, 100, 1100, "Balcony railing (1100 high)"),
    ("W39", G100, 8600, 100, 8600, 800, 1100, "Balcony side railing (1100 high)"),
]

CURTAIN = [
    ("CW1", "M_Storefront", 9100, 2200, 13800, 2200, None, "Balcony sliding doors (glass)"),
]

# (id, wall, family, type, position along plan in mm (x or y), sill, note)
DOORS = [
    ("D01", "W04", "M_Door-Passage-Single-Flush", "900 x 2100mm", 5300, 0, "Master bedroom"),
    ("D02", "W11", "M_Door-Passage-Single-Flush", "900 x 2100mm", 5160, 0, "Bedroom 2"),
    ("D03", "W11", "M_Door-Passage-Single-Flush", "900 x 2100mm", 6470, 0, "Bedroom 3"),
    ("D04", "W12", "M_Door-Passage-Single-Flush", "750 x 2100mm", 2450, 0, "Master bath"),
    ("D05", "W12", "M_Door-Passage-Single-Flush", "900 x 2100mm", 5150, 0, "Bedroom 4"),
    ("D06", "W12", "M_Door-Passage-Single-Flush", "750 x 2100mm", 7040, 0, "Bath 2"),
    ("D07", "W26", "M_Door-Passage-Single-Flush", "750 x 2100mm", 10650, 0, "WC"),
    ("D08", "W29", "M_Door-Passage-Single-Flush", "900 x 2000mm", 9600, 0, "Household shelter"),
    ("D09", "W33", "M_Door-Exterior-Single-Two_Lite", "900 x 2100mm", 8200, 0, "Main entrance"),
]

WINDOWS = [
    ("N01", "W02", "M_Window-Casement-Double", "1200 x 1500mm", 900, 600, "Master bedroom (left)"),
    ("N02", "W02", "M_Window-Casement-Double", "1200 x 1500mm", 2300, 600, "Master bedroom (right)"),
    ("N03", "W05", "M_Window-Casement-Double", "1200 x 1500mm", 4450, 600, "Bedroom 2"),
    ("N04", "W08", "M_Window-Casement-Double", "1200 x 1500mm", 7150, 600, "Bedroom 3"),
    ("N05", "W15", "M_Window-Casement-Double", "1200 x 1500mm", 4450, 600, "Bedroom 4"),
    ("N06", "W16", "M_Window-Fixed", "750 x 900mm", 1560, 1200, "Master bath"),
    ("N07", "W17", "M_Window-Fixed", "750 x 900mm", 6430, 1200, "Bath 2"),
    ("N08", "W25", "M_Window-Fixed", "900 x 1200mm", 9700, 900, "Yard"),
    ("N09", "W33", "M_Window-Casement-Double", "1200 x 1500mm", 3600, 600, "Living (east wall)"),
]

# Plain openings, no door (where the plan shows sliding doors): (id, wall, from, to, height, note)
OPENINGS = [
    ("O01", "W12", 8700, 9600, 2100, "Kitchen sliding door (to corridor)"),
    ("O02", "W32", 5950, 7250, 2100, "Kitchen sliding glass (to dining)"),
]

# Floor outline (outer faces), clockwise in plan
FLOOR = [(0, 1150), (3000, 1150), (3000, 800), (8600, 800), (8600, 0), (14000, 0),
         (14000, 8975), (12960, 8975), (12960, 11250), (9510, 11250), (9510, 10230),
         (9110, 10230), (9110, 9180), (8410, 9180), (8410, 7950), (5700, 7950),
         (5700, 9350), (3000, 9350), (3000, 7950), (0, 7950)]
