"""sw-dc board: 4 low-side switches, 44.0 x 36.0 mm, 2 layers.

Loads (J3-J6) along the bottom edge, supply (J2) and control (J1) on the top edge.  The four channels are copies
of one column: terminal, flyback diode, FET, gate resistors from the edge inwards.
Top: VLOAD pour carries the sum of the channels (up to 8 A) from J2 to every terminal; OUTn and the FET sources
are islands in it.  Supply row above the channels: fuse F1 from the VIN island of J2.1, C1, electrolytic C2.
Only ground copper within 4 mm of the mounting holes on both sides (the M3 head must not bridge two nets).  Bottom: ground plane; only the IN lines run there, vertically or along the top edge, so the
return current of the channels has the whole width below y = 19 free on its way to J2.2.
Axes: mm, X right, Y up, origin - lower-left corner.
"""
SIZE = (44.0, 36.0)
LAYERS = 2
COL = [6.25, 16.75, 27.25, 37.75]              # channel centres, 10.5 mm pitch (the terminal body is 10 mm wide)

PLACE = {
    "J2": (12.6, 32.0, 180),                   # supply: VIN at x 15.1, GND at x 10.1, wires from the top edge
    "J1": (22.0, 33.9, 90),                    # IN1..IN4, GND from left to right
    "F1": (17.55, 26.0, 0),                    # VIN pad left (under J2.1), VLOAD pad right
    "C1": (23.9, 26.0, 0),
    "C2": (31.0, 25.6, 0),
}
BOTTOM = {
    "TP1": (7.2, 22.0, 0), "TP2": (20.95, 21.8, 0), "TP3": (31.45, 21.8, 0), "TP4": (41.95, 21.2, 0),
    "TP5": (14.6, 21.8, 0), "TP6": (26.2, 21.0, 0), "TP7": (36.4, 21.0, 0),
}
EXTRA = [("H1", "MountingHole:MountingHole_3.2mm_M3", 3.6, 32.4, 0),
         ("H2", "MountingHole:MountingHole_3.2mm_M3", 40.4, 32.4, 0)]

OVERHANG = {"H1", "H2"}                       # 3.6 mm to the edge: the M3 head (r 3) still fits on the board

CLASSES = {"Power": (1.0, ["VLOAD", "OUT1", "OUT2", "OUT3", "OUT4"])}
SOLID_PADS = {"J2.1", "J2.2", "F1.1", "F1.2", "C1.1", "C1.2", "C2.1", "C2.2"}
TRACKS = [
    # control: bottom layer; IN1 goes round J2 along the board edge, the others spread to the right
    ("IN1", "B", 0.2, ["J1.1", (21.0, 34.9), (8.7, 34.9), (7.7, 33.9), (7.7, 22.9), (7.2, 22.4), (7.2, 20.1)]),
    ("IN1", "F", 0.2, [(7.2, 20.1), (9.9, 20.1), (10.45, 19.55), "R1.1"]),
    ("IN2", "B", 0.2, ["J1.2", (24.54, 26.2), (20.95, 22.6), (20.95, 20.1)]),
    ("IN3", "B", 0.2, ["J1.3", (27.08, 26.9), (31.45, 22.5), (31.45, 20.1)]),
    ("IN4", "B", 0.2, ["J1.4", (31.1, 32.4), (34.0, 32.4), (41.95, 22.0), (41.95, 20.1)]),
    ("VLOAD", "B", 0.5, [(16.1, 21.8), "TP5.1"]),
    ("GND", "F", 0.8, ["C1.2", (25.375, 24.3), (26.4, 24.3)]),
    ("GND", "F", 1.0, ["C2.2", (35.9, 25.6)]),
]
VIAS = [("IN1", 7.2, 20.1), ("IN2", 20.95, 20.1), ("IN3", 31.45, 20.1), ("IN4", 41.95, 20.1),
        ("VLOAD", 16.1, 21.8), ("GND", 36.0, 34.0),
        ("GND", 25.375, 24.3), ("GND", 26.4, 24.3), ("GND", 35.9, 24.9), ("GND", 35.9, 26.3)]
ZONES = [
    ("GND", "B", None, {"spoke": 1.0}),
    ("VLOAD", "F", None, {"spoke": 1.0}),
    ("GND", "F", [(0, 27.9), (8.2, 27.9), (8.2, 29.7), (12.4, 29.7), (12.4, 36.0), (0, 36.0)],
     {"priority": 1, "spoke": 1.0}),                                         # around J2.2 and H1
    ("GND", "F", [(17.9, 30.7), (35.4, 30.7), (35.4, 27.9), (44.0, 27.9), (44.0, 36.0), (17.9, 36.0)],
     {"priority": 1, "spoke": 0.5}),                                         # around the header and H2
    ("VIN", "F", (13.0, 24.1, 17.3, 34.6), {"priority": 2, "solid": True}),
]
TEXTS = [
    ("sw-dc 0.3", 26.5, 14.5, "B", 1.2),
    ("3-24V  2A/ch  F1 12A", 26.5, 12.5, "B", 1.0),
    ("GND", 9.9, 26.3, "F", 1.0), ("+ F1 12A", 17.55, 23.0, "F", 0.9),
    ("+", 15.1, 28.9, "B", 1.2), ("GND", 10.1, 28.9, "B", 0.8),
    ("IN1", 22.0, 31.1, "F", 0.8), ("2", 24.54, 31.1, "F", 0.8), ("3", 27.08, 31.1, "F", 0.8),
    ("4", 29.62, 31.1, "F", 0.8), ("GND", 32.3, 31.1, "F", 0.8),
    ("IN1", 5.0, 22.0, "B", 0.8), ("IN2", 18.6, 21.0, "B", 0.8), ("IN3", 33.8, 21.8, "B", 0.8),
    ("IN4", 39.6, 21.0, "B", 0.8), ("VLOAD", 14.6, 20.0, "B", 0.8), ("GND", 26.2, 19.2, "B", 0.8),
    ("GND", 36.4, 19.2, "B", 0.8),
]

for _k, _x in enumerate(COL):
    _n = _k + 1
    PLACE.update({
        f"J{_n + 2}": (_x, 4.0, 0),                       # VLOAD left, OUT right, wires from the bottom edge
        f"D{_n}": (_x, 11.6, 0),                          # cathode above the VLOAD pin, anode above the OUT pin
        f"Q{_n}": (_x + 2.5, 15.5, 270),                  # drain down to the diode, source left, gate right
        f"R{2 * _n}": (_x + 2.7, 18.19, 180),             # gate pull-down: gate right, ground left
        f"R{2 * _n - 1}": (_x + 4.2, 18.7, 270),          # gate series: IN up, gate down
    })
    _g = f"G{_n}"
    TRACKS += [
        (_g, "F", 0.25, [f"Q{_n}.1", f"R{2 * _n}.1", f"R{2 * _n - 1}.2"]),
    ]
    if _n > 1:
        TRACKS.append((f"IN{_n}", "F", 0.2, [(_x + 4.2, 20.1), f"R{2 * _n - 1}.1"]))
    ZONES += [
        (f"OUT{_n}", "F", (_x + 0.3, 2.5, _x + 4.95, 15.1), {"priority": 2, "solid": True}),
        ("GND", "F", (_x - 0.1, 15.5, _x + 2.6, 19.3), {"priority": 3, "solid": True}),
    ]
    VIAS += [("GND", _x + 0.4, _y) for _y in (16.2, 17.2, 18.2)] + [("GND", _x + 1.3, 17.8), ("GND", _x + 1.3, 18.8)]
    SOLID_PADS |= {f"J{_n + 2}.2", f"Q{_n}.2", f"Q{_n}.3"}
    TEXTS += [("+", _x - 2.5, 9.0, "F", 1.0), (f"OUT{_n}", _x + 2.5, 9.0, "F", 1.0)]
