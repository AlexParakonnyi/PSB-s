"""ssr-ac-16a board: mains on the left, low voltage on the right.

The triac stands at the top edge with its insulated tab flush with the edge: it is bolted to an external heatsink
(<= 5.5 K/W) or to the wall of a metal enclosure.  An 8 mm isolation strip (x 51..59, no copper on any layer) runs
under the optocoupler, with a 2 mm slot under it.  Mains groups keep >= 3.2 mm from each other: line (L, L_F, GT),
load (LOAD, MA, SN) and N; only the pins of the triac and optocoupler themselves are closer.  10 A paths: L, L_F
and N on both layers, LOAD on the top only (the gate resistor R6 sits on the bottom under it).
"""
SIZE = (80.0, 46.0)
LAYERS = 2
XO = 55.0                        # optocoupler centre = middle of the isolation strip
YU = 37.0                        # optocoupler row
XQ = 42.0                        # triac pin 1 (L_F); pins L_F, LOAD, GT from left to right
YQ = 46.0 - 3.15                 # triac pins: tab flush with the top edge
XT = 5.0                         # terminal pins

PLACE = {
    "Q2": (XQ, YQ, 0),
    "U1": (XO, YU, 180),
    "F1": (24.9, 38.0, 0),
    "J2": (XT, 37.25, 90), "J3": (XT, 21.15, 90),
    "RV1": (23.8, 27.5, 180),
    "C1": (31.0, 23.5, 90),
    "R7": (35.5, 22.0, 90),
    "R5": (46.6, 32.0, 180),
    # low voltage
    "R3": (62.8, 34.46, 180),
    "Q1": (64.0, 38.2, 180),
    "R1": (68.2, 37.25, 180),
    "R2": (66.6, 35.5, 270),
    "D1": (61.6, 42.0, 90),
    "R4": (63.6, 42.79, 180),
    "TH1": (62.5, 44.3, 180),
    "J1": (77.0, 31.0, 0),
}
BOTTOM = {"R6": (XQ + 2.54, 37.0, 180),
          "TP1": (73.5, 31.0, 0), "TP2": (73.5, 28.46, 0), "TP3": (73.5, 25.92, 0), "TP4": (73.5, 23.38, 0),
          "TP5": (70.0, 12.0, 0)}
CLASSES = {"Mains": (2.0, ["L", "L_F", "N", "LOAD"])}
DEFAULT = (0.25, 0.2)
TRACKS = [
    # ---- 10 A paths
    ("L", "F", 2.5, ["J2.2", "F1.1"]), ("L", "B", 2.5, ["J2.2", "F1.1"]),
    ("N", "F", 3.0, ["J2.1", "J3.2"]), ("N", "B", 3.0, ["J2.1", "J3.2"]),
    ("N", "F", 2.0, ["RV1.2", (XT, 29.55)]),
    ("L_F", "F", 2.5, ["F1.2", (39.0, YQ)]), ("L_F", "B", 2.5, ["F1.2", (39.0, YQ)]),
    ("L_F", "F", 1.2, [(39.0, YQ), "Q2.1"]), ("L_F", "B", 1.2, [(39.0, YQ), "Q2.1"]),
    ("L_F", "F", 2.0, ["F1.2", (36.05, 31.0), "C1.2", "RV1.1"]),
    ("LOAD", "F", 1.8, ["Q2.2", (XQ + 2.54, 36.5)]),
    ("LOAD", "F", 2.5, ["R7.1", (35.5, 17.4), "J3.1"]),
    
    # ---- mains, small signals
    ("SN", "F", 0.8, ["R7.2", "C1.1"]),
    ("MA", "F", 0.6, ["U1.6", "R5.1"]),
    ("GT", "F", 0.6, ["Q2.3", (XO - 4.765, YQ), "U1.4"]),
    ("GT", "B", 0.5, ["Q2.3", (49.3, 41.0), (49.3, 37.0), "R6.1"]),
    ("L_F", "B", 0.8, ["Q2.1", (39.8, 41.0), (39.8, 37.0), "R6.2"]),
    # ---- low voltage
    ("A", "F", 0.3, ["R3.2", "U1.1"]),
    ("K", "F", 0.3, ["Q1.3", (61.0, 37.0), "U1.2"]),
    ("K", "F", 0.25, ["D1.1", (61.6, 39.0), "Q1.3"]),
    ("G", "F", 0.25, ["R1.2", "Q1.1"]),
    ("G", "F", 0.25, ["R2.1", (66.6, 37.25)]),
    ("LA", "F", 0.25, ["R4.2", "D1.2"]),
    ("VCC", "F", 0.4, ["J1.1", (70.0, 31.0), (70.0, 42.79), "R4.1"]),
    ("VCC", "B", 0.4, [(70.0, 33.2), (63.71, 33.2)]),
    ("VCC", "F", 0.4, [(63.71, 33.2), "R3.1"]),
    ("IN", "F", 0.25, ["J1.2", (68.71, 28.46), "R1.1"]),
    ("TEMP", "B", 0.25, ["J1.3", "TP3.1", (72.0, 25.92), (72.0, 38.0), (66.0, 44.3)]),
    ("TEMP", "F", 0.25, [(66.0, 44.3), "TH1.1"]),
    ("VCC", "B", 0.4, ["J1.1", "TP1.1"]),
    ("IN", "B", 0.25, ["J1.2", "TP2.1"]),
    ("GND", "B", 0.4, ["J1.4", "TP4.1"]),
]
VIAS = [("VCC", 70.0, 33.2), ("VCC", 63.71, 33.2), ("TEMP", 66.0, 44.3),
        ("GND", 66.6, 34.2), ("GND", 64.94, 40.2), ("GND", 61.0, 44.3), ("GND", 66.5, 38.6), ("GND", 61.0, 30.0), ("GND", 75.0, 44.0),
        ("GND", 61.0, 15.0), ("GND", 75.0, 15.0), ("GND", 68.0, 22.0)]
# LOAD: wide copper from the triac down to the load lane (top only)
ZONES = [
    ("LOAD", "F", [(XQ - 1.2, 36.8), (XQ + 3.3, 36.8), (XQ + 3.3, 15.0), (2.0, 15.0), (2.0, 19.8), (XQ - 1.2, 19.8)],
     {"solid": True, "clearance": 0.5}),
    ("GND", "F", (59.0, 0.3, 79.7, 45.7), {"clearance": 0.3}),
    ("GND", "B", (59.0, 0.3, 79.7, 45.7), {"clearance": 0.3}),
]
KEEPOUTS = [("ISO", (51.0, 0.0, 59.0, 46.0), "*", "tvz")]
CUTOUTS = [(54.0, YU - 4.5, 56.0, YU + 4.5)]
EXTRA = [("H1", "MountingHole:MountingHole_3.2mm_M3", 13.0, 5.0, 0),
         ("H2", "MountingHole:MountingHole_3.2mm_M3", 44.0, 5.0, 0),
         ("H3", "MountingHole:MountingHole_3.2mm_M3", 75.5, 4.5, 0),
         ("H4", "MountingHole:MountingHole_3.2mm_M3", 75.5, 41.5, 0)]
OVERHANG = {"J2", "J3", "Q2"}
OVER_SLOT = {"U1"}
SILK = [("F", 0.25, [(XO, 0.6), (XO, YU - 5.2)]), ("F", 0.25, [(XO, YU + 5.2), (XO, 45.4)]),
        ("B", 0.25, [(XO, 0.6), (XO, YU - 5.2)]), ("B", 0.25, [(XO, YU + 5.2), (XO, 45.4)])]
TEXTS = [
    ("СЕТЬ 110–120 В~", 28.0, 11.6, "F", 1.2),
    ("ОПАСНО", 28.0, 9.4, "F", 1.2),
    ("СЕТЬ 110–120 В~", 28.0, 11.6, "B", 1.2),
    ("ОПАСНО", 28.0, 9.4, "B", 1.2),
    ("ssr-ac-16a 0.3", 67.0, 9.0, "F", 1.0),
    ("3,3 В", 67.0, 18.0, "F", 1.0),
    ("VCC", 77.0, 33.6, "F", 0.8), ("GND", 77.0, 20.8, "F", 0.8),
    ("IN", 70.8, 27.2, "F", 0.8), ("TEMP", 70.0, 24.6, "F", 0.8),
    ("L", 11.0, 44.6, "F", 1.0), ("AC IN", 16.5, 44.6, "F", 0.8),
    ("N", 11.2, 31.4, "F", 1.0), ("LOAD", 13.0, 13.2, "F", 1.0),
    ("РАДИАТОР", 44.5, 39.5, "F", 0.8),
    ("VCC IN TEMP GND", 67.0, 18.0, "B", 0.8),
]
