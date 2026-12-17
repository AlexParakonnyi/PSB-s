"""sw-dc: 4-channel low-side N-MOSFET switch for DC loads 3-24 V, up to 2 A per channel, PWM up to 25 kHz.

Typical loads: LED strings, blowers, inputs of solid-state relays.  Gate from IN through 100 R,
100 k pull-down keeps the load off while the controller resets.
"""
from kit import LIB, NOBOM, SIDE, FET, TP15, TPX, c, flag, r

NAME = "sw-dc"
TITLE = "sw-dc: 4 ключа AO3400A, 3–24 В, до 2 А на канал"
REV = "0.2"
DATE = "2026-12-17"
SOURCE = "Расчёты — docs/architecture.md, раздел 3.1"

TB2 = f"{LIB}:TerminalBlock_Kefa_KF301-5.0-2P_P5.00mm"
HDR5 = "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical"
SMA = "Diode_SMD:D_SMA"

PARTS = [
    ("J1", "Connector_Generic:Conn_01x05", "CTRL", HDR5, "", 20, 50, 0,
     {"1": "IN1", "2": "IN2", "3": "IN3", "4": "IN4", "5": "GND"}, NOBOM),
    ("J2", "Connector:Screw_Terminal_01x02", "POWER", TB2, "C474881", 20, 80, 0,
     {"1": "VLOAD", "2": "GND"}, {}),
    c("C1", "10uF 50V", "C89632", 34, 80, "VLOAD", "GND", fp="Capacitor_SMD:C_1206_3216Metric"),
    flag(1, 46, 76, "VLOAD"),
    flag(2, 54, 76, "GND"),
]

for k in range(4):
    n = k + 1
    x = 70 + k * 40
    PARTS += [
        r(f"R{2 * n - 1}", "100", "C25076", x, 50, f"IN{n}", f"G{n}"),
        r(f"R{2 * n}", "100k", "C25741", x + 10, 50, f"G{n}", "GND"),
        ("Q%d" % n, "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23", "C20917",
         x + 4, 70, 0, {"1": f"G{n}", "2": "GND", "3": f"OUT{n}"}, FET),
        ("D%d" % n, "Diode:SS34", "SS34", SMA, "C8678", x, 92, 90,
         {"1": "VLOAD", "2": f"OUT{n}"}, {"ref_at": (-2.6, -1.0, "left"), "val_at": (-2.6, 1.0, "left")}),
        ("J%d" % (n + 2), "Connector:Screw_Terminal_01x02", f"LOAD{n}", TB2, "C474881", x + 14, 92, 0,
         {"1": "VLOAD", "2": f"OUT{n}"}, {}),
    ]

# test pads for the spring-probe fixture (docs/architecture.md, 9): the loads are probed at the terminals
PARTS += [(f"TP{i + 1}", "Connector:TestPoint", net, TP15, "", 20 + 7 * i, 112, 0, {"1": net}, TPX)
          for i, net in enumerate(["IN1", "IN2", "IN3", "IN4", "VLOAD", "GND", "GND"])]

NOTES = [
    (14, 14, 2.0, "sw-dc: 4 ключа нижнего плеча (N-MOSFET), нагрузка 3–24 В постоянного тока"),
    (14, 18, 1.27,
     "Вход IN1–IN4: логика 3,3 В, высокий — включено. R 100 Ом в затворе, 100 кОм к земле: при перезагрузке контроллера выключено.\n"
     "AO3400A: 30 В, 48 мОм макс. при 2,5 В на затворе — открывается от 3,3 В. 2 А длительно (≈ 0,2 Вт), 3 А кратко (≈ 0,43 Вт).\n"
     "ШИМ до 25 кГц (заряд затвора 7 нКл, фронт ≈ 60 нс). Нагрузка: «+» к VLOAD, «−» к OUTn (клеммы LOADn).\n"
     "D1–D4 SS34 — гасят выброс от моторов и реле; для светодиодов и гирлянды не нужны, но не мешают.\n"
     "Вход покупного SSR (SSR-40DA): «+» SSR к VLOAD = 5 В, «−» к OUTn."),
]
