"""ssr-ac-2ch board: low-voltage side on the left, mains on the right.

An 8 mm isolation strip (x 23..31, no copper on any layer) runs under the optocouplers, with a 2 mm slot under each
of them.  Mains nets fall into three groups that keep >= 3.2 mm from each other: line (L, L_F, GTn), each load
(LOADn, MAn, SNn) and N; only the pins of the triacs and optocouplers themselves are closer.  The L_F bus and N run
on the bottom, the load lines on the top.  No copper pours on the mains side.
"""
SIZE = (92.0, 58.0)
LAYERS = 2
Y1, Y2 = 43.16, 27.06            # channel rows (optocoupler centres)
XO = 27.0                        # optocoupler centre = middle of the isolation strip
X0 = 48.0                        # triac pin 1 (L_F); rotated 180: GT, LOAD, L_F from left to right
XT = 85.0                        # terminal pins
XLF = 36.5                       # L_F trunk (bottom)
XN = 79.5                        # N line (bottom)

PLACE = {
    "J1": (3.5, 39.0, 0),
    "F1": (50.0, 7.0, 180),
    "RV1": (69.0, 19.8, 0),
    "J2": (XT, 9.75, 270), "J4": (XT, 25.85, 270), "J3": (XT, 41.95, 270),
}
BOTTOM = {"TP1": (7.0, 39.0, 0), "TP2": (7.0, 36.46, 0), "TP3": (7.0, 33.92, 0), "TP4": (7.0, 31.38, 0),
          "TP5": (7.0, 16.0, 0)}
CLASSES = {"Mains": (1.0, ["L", "L_F", "N", "LOAD1", "LOAD2"])}
DEFAULT = (0.25, 0.2)
TRACKS = [
    # ---- low voltage
    ("VCC", "B", 0.4, ["J1.1", "TP1.1", (10.0, 39.0)]),
    ("VCC", "B", 0.4, [(10.0, Y2 - 5.6), (10.0, Y1 + 2.54)]),
    ("IN1", "B", 0.25, ["J1.2", "TP2.1"]),
    ("IN2", "B", 0.25, ["J1.3", "TP3.1"]),
    ("GND", "B", 0.4, ["J1.4", "TP4.1"]),
    ("IN1", "F", 0.25, ["J1.2", (8.5, 36.46), (8.5, Y1 - 0.05), "R1.1"]),
    ("IN2", "F", 0.25, ["J1.3", (8.5, 33.92), (8.5, Y2 - 0.05), "R11.1"]),
    # ---- mains
    ("L", "F", 1.0, ["J2.1", (81.5, 10.0), (64.15, 10.0), "F1.1"]),
    ("L_F", "B", 1.0, ["F1.2", (XLF, 9.35), (XLF, Y1 - 8.5)]),
    ("N", "B", 1.0, ["J2.2", (XN, 6.0), (XN, 38.2), "J3.2"]),
    ("N", "B", 1.0, ["J4.2", (XN, 22.1)]),
    ("N", "B", 1.0, ["RV1.2", (XN, 17.6)]),
    ("L_F", "B", 1.0, ["RV1.1", (66.0, Y2 - 8.5)]),
]
VIAS = []
for _n, _y in ((1, Y1), (2, Y2)):
    _b = 10 * (_n - 1)
    R = lambda k: f"R{_b + k}"
    Q, U, D, C, QT = f"Q{_n}", f"U{_n}", f"D{_n}", f"C{_n}", f"Q{_n + 2}"
    J = "J3" if _n == 1 else "J4"
    PLACE.update({
        U: (XO, _y, 0),
        R(5): (35.8, _y + 2.54, 0),
        QT: (X0, _y - 2.54, 180),
        R(7): (54.0, _y - 0.4, 270),
        C: (58.5, _y - 3.36, 0),
        R(3): (18.6, _y + 2.54, 0),
        Q: (18.5, _y - 1.0, 0),
        R(1): (14.5, _y - 0.05, 0),
        R(2): (16.0, _y - 1.6, 270),
        D: (20.2, _y - 4.2, 270),
        R(4): (17.5, _y - 5.6, 0),
    })
    BOTTOM[R(6)] = (39.0, _y - 4.5, 270)
    TRACKS += [
        # low voltage
        (f"A{_n}", "F", 0.3, [f"{R(3)}.2", f"{U}.1"]),
        (f"K{_n}", "F", 0.3, [f"{Q}.3", (20.44, _y), f"{U}.2"]),
        (f"K{_n}", "F", 0.25, [f"{D}.1", (20.2, _y - 1.75), f"{Q}.3"]),
        (f"G{_n}", "F", 0.25, [f"{R(1)}.2", f"{Q}.1"]),
        (f"G{_n}", "F", 0.25, [f"{R(2)}.1", (16.0, _y - 0.05)]),
        ("GND", "F", 0.3, [f"{R(2)}.2", f"{Q}.2"]),
        (f"LA{_n}", "F", 0.25, [f"{R(4)}.2", (19.4, _y - 5.6), f"{D}.2"]),
        ("VCC", "F", 0.4, [(10.0, _y + 2.54), f"{R(3)}.1"]),
        ("VCC", "F", 0.3, [(10.0, _y - 5.6), f"{R(4)}.1"]),
        # mains
        (f"MA{_n}", "F", 0.6, [f"{U}.6", f"{R(5)}.1"]),
        (f"GT{_n}", "F", 0.6, [f"{U}.4", f"{QT}.3"]),
        (f"GT{_n}", "B", 0.5, [f"{QT}.3", (40.0, _y - 2.54), f"{R(6)}.1"]),
        ("L_F", "B", 1.0, [f"{R(6)}.2", (39.0, _y - 8.5)]),
        ("L_F", "B", 1.0, [(XLF, _y - 8.5), (66.0, _y - 8.5), f"{C}.2"]),
        ("L_F", "B", 1.0, [f"{QT}.1", (50.5, _y - 5.04), (50.5, _y - 8.5)]),
        (f"LOAD{_n}", "F", 1.0, [f"{R(5)}.2", (45.46, _y + 2.54), f"{QT}.2"]),
        (f"LOAD{_n}", "F", 1.0, [(45.46, _y + 2.54), f"{R(7)}.1", f"{J}.1"]),
        (f"SN{_n}", "F", 0.6, [f"{R(7)}.2", f"{C}.1"]),
    ]
    VIAS += [("VCC", 10.0, _y + 2.54), ("VCC", 10.0, _y - 5.6), ("GND", 16.0, _y - 3.0),
             ("GND", 12.0, _y + 4.5), ("GND", 21.0, _y - 6.5)]
VIAS += [("GND", 3.5, 28.0), ("GND", 12.0, 12.0), ("GND", 18.0, 20.0), ("GND", 18.0, 52.0), ("GND", 10.0, 50.0)]

ZONES = [("GND", "F", (0.3, 0.3, 23.0, 57.7), {"clearance": 0.3}),
         ("GND", "B", (0.3, 0.3, 23.0, 57.7), {"clearance": 0.3})]
KEEPOUTS = [("ISO", (23.0, 0.0, 31.0, 58.0), "*", "tvz")]
CUTOUTS = [(26.0, Y1 - 4.5, 28.0, Y1 + 4.5), (26.0, Y2 - 4.5, 28.0, Y2 + 4.5)]
EXTRA = [("H1", "MountingHole:MountingHole_3.2mm_M3", 4.0, 4.0, 0),
         ("H2", "MountingHole:MountingHole_3.2mm_M3", 4.0, 54.0, 0),
         ("H3", "MountingHole:MountingHole_3.2mm_M3", 50.0, 54.0, 0),
         ("H4", "MountingHole:MountingHole_3.2mm_M3", 75.0, 54.0, 0)]
OVERHANG = {"J2", "J3", "J4"}
OVER_SLOT = {"U1", "U2"}

SILK = [("F", 0.25, [(XO, 0.6), (XO, Y2 - 5.2)]), ("F", 0.25, [(XO, Y2 + 5.2), (XO, Y1 - 5.2)]),
        ("F", 0.25, [(XO, Y1 + 5.2), (XO, 57.4)]),
        ("B", 0.25, [(XO, 0.6), (XO, Y2 - 5.2)]), ("B", 0.25, [(XO, Y2 + 5.2), (XO, Y1 - 5.2)]),
        ("B", 0.25, [(XO, Y1 + 5.2), (XO, 57.4)])]
TEXTS = [
    ("СЕТЬ 110–120 В~", 62.5, 55.4, "F", 1.1),
    ("ОПАСНО", 62.5, 53.2, "F", 1.1),
    ("СЕТЬ 110–120 В~", 62.5, 55.4, "B", 1.1),
    ("ОПАСНО", 62.5, 53.2, "B", 1.1),
    ("ssr-ac-2ch 0.2", 13.0, 12.0, "F", 1.0),
    ("3,3 В", 13.0, 54.0, "F", 1.0),
    ("VCC", 3.5, 41.6, "F", 0.8), ("GND", 3.5, 28.8, "F", 0.8),
    ("IN1", 11.4, Y1 + 1.25, "F", 0.8), ("IN2", 11.4, Y2 + 1.25, "F", 0.8),
    ("CH1", 22.0, Y1 - 6.6, "F", 0.8), ("CH2", 22.0, Y2 - 6.6, "F", 0.8),
    ("L", 76.5, 13.5, "F", 1.2), ("N", 76.5, 6.0, "F", 1.2),
    ("LOAD2", 75.5, 31.2, "F", 1.0), ("N", 76.5, 22.1, "F", 1.2),
    ("LOAD1", 75.5, 47.3, "F", 1.0), ("N", 76.5, 38.2, "F", 1.2),
    ("AC IN", 72.0, 2.6, "F", 1.0),
    ("VCC IN1 IN2 GND", 12.0, 9.5, "B", 0.8),
]
