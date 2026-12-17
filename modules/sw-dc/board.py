"""sw-dc board: 4 low-side switches, 44.0 x 31.5 mm, 2 layers.

Loads (J3-J6) along the bottom edge, supply (J2) and control (J1) on the top edge.  The four channels are copies
of one column: terminal, flyback diode, FET, gate resistors from the edge inwards.
Top: VLOAD pour carries the sum of the channels (up to 8 A) from J2 to every terminal; OUTn and the FET sources
are islands in it.  Bottom: ground plane; only the IN lines run there, vertically or along the top edge, so the
return current of the channels has the whole width below y = 19 free on its way to J2.2.
Axes: mm, X right, Y up, origin - lower-left corner.
"""
SIZE = (44.0, 31.5)
LAYERS = 2
COL = [6.25, 16.75, 27.25, 37.75]              # channel centres, 10.5 mm pitch (the terminal body is 10 mm wide)

PLACE = {
    "J2": (12.6, 27.5, 180),                   # supply: VLOAD at x 15.1, GND at x 10.1, wires from the top edge
    "J1": (22.0, 29.4, 90),                    # IN1..IN4, GND from left to right
    "C1": (19.0, 25.8, 90),                    # between the two connectors: VLOAD pad down, GND pad up
}
BOTTOM = {
    "TP1": (7.2, 22.0, 0), "TP2": (20.95, 21.8, 0), "TP3": (31.45, 21.8, 0), "TP4": (41.95, 21.2, 0),
    "TP5": (14.6, 21.8, 0), "TP6": (26.2, 21.0, 0), "TP7": (36.4, 21.0, 0),
}
EXTRA = [("H1", "MountingHole:MountingHole_3.2mm_M3", 3.6, 27.9, 0),
         ("H2", "MountingHole:MountingHole_3.2mm_M3", 40.4, 27.9, 0)]

OVERHANG = {"H1", "H2"}                       # 3.6 mm to the edge: the M3 head (r 3) still fits on the board

CLASSES = {"Power": (1.0, ["VLOAD", "OUT1", "OUT2", "OUT3", "OUT4"])}
SOLID_PADS = {"J2.1", "J2.2", "C1.1", "C1.2"}
TRACKS = [
    # control: bottom layer; IN1 goes round J2 along the board edge, the others spread to the right
    ("IN1", "B", 0.2, ["J1.1", (21.0, 30.4), (8.2, 30.4), (7.2, 29.4), (7.2, 20.1)]),
    ("IN1", "F", 0.2, [(7.2, 20.1), (9.9, 20.1), (10.45, 19.55), "R1.1"]),
    ("IN2", "B", 0.2, ["J1.2", (24.54, 26.2), (20.95, 22.6), (20.95, 20.1)]),
    ("IN3", "B", 0.2, ["J1.3", (27.08, 26.9), (31.45, 22.5), (31.45, 20.1)]),
    ("IN4", "B", 0.2, ["J1.4", (31.1, 27.9), (35.6, 27.9), (41.95, 21.5), (41.95, 20.1)]),
]
VIAS = [("IN1", 7.2, 20.1), ("IN2", 20.95, 20.1), ("IN3", 31.45, 20.1), ("IN4", 41.95, 20.1),
        ("VLOAD", 14.6, 21.8), ("GND", 18.4, 29.0), ("GND", 19.6, 29.0), ("GND", 36.0, 29.5)]
ZONES = [
    ("GND", "B", None, {"spoke": 1.0}),
    ("VLOAD", "F", None, {"spoke": 1.0}),
    ("GND", "F", (0, 25.2, 12.4, 31.5), {"priority": 1, "spoke": 1.0}),       # around J2.2
    ("GND", "F", (17.9, 26.2, 44.0, 31.5), {"priority": 1, "spoke": 0.5}),    # around the header
]
TEXTS = [
    ("sw-dc 0.2", 26.5, 14.5, "B", 1.2),
    ("3-24V  2A/ch", 26.5, 12.5, "B", 1.0),
    ("VLOAD", 15.4, 22.6, "F", 1.0), ("GND", 10.1, 22.6, "F", 1.0),
    ("IN1", 22.0, 26.6, "F", 0.8), ("2", 24.54, 26.6, "F", 0.8), ("3", 27.08, 26.6, "F", 0.8),
    ("4", 29.62, 26.6, "F", 0.8), ("GND", 32.3, 26.6, "F", 0.8),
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
