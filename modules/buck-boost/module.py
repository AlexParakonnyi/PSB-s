"""Buck-boost module: TPS63802, 1.3-5.5 V in -> 3.3 V (default) or 5.0 V (solder jumper), up to 2 A.

The core (U1, L1, C1-C3, R1, R2) is the 3.3 V stage of an earlier board of the author.
Added for stand-alone use: connectors, EN pull-up with an external EN pin, PG output, 5 V select (R3 + JP1).
"""
from kit import LIB, C0603, HDR3, IC, NOBOM, SIDE, SJ_OPEN, c, flag, r

NAME = "buck-boost"
TITLE = "Buck-boost TPS63802: 1,3–5,5 В → 3,3 В / 5,0 В, до 2 А"
REV = "0.1"
DATE = "2026-12-05"
SOURCE = "Ядро — прежняя плата автора; расчёты — docs/architecture.md, раздел 5"

PARTS = [
    ("J1", "Connector_Generic:Conn_01x03", "IN", HDR3, "", 24, 44, 0,
     {"1": "VIN", "2": "GND", "3": "EN"}, NOBOM),
    c("C1", "22uF 10V", "C86295", 40, 44, "VIN", "GND", fp=C0603),
    r("R4", "1M", "C26083", 54, 44, "VIN", "EN"),
    ("U1", f"{LIB}:TPS63802DLAR", "TPS63802DLAR", f"{LIB}:TI_VSON-HR-10_DLA0010A", "C2845237", 86, 44, 0,
     {"1": "EN", "2": "GND", "3": "GND", "4": "FB", "5": "PG", "6": "VOUT", "7": "SW2", "8": "GND",
      "9": "SW1", "10": "VIN"}, IC),
    ("J2", "Connector_Generic:Conn_01x03", "OUT", HDR3, "", 124, 44, 0,
     {"1": "VOUT", "2": "GND", "3": "PG"}, NOBOM),
    ("L1", "Device:L", "0.47uH", f"{LIB}:L_Murata_DFE252012F", "C703140", 40, 68, 0,
     {"1": "SW1", "2": "SW2"}, SIDE),
    c("C2", "22uF 10V", "C86295", 54, 68, "VOUT", "GND", fp=C0603),
    c("C3", "22uF 10V", "C86295", 68, 68, "VOUT", "GND", fp=C0603),
    r("R1", "510k", "C11616", 82, 68, "VOUT", "FB"),
    r("R2", "91k", "C4147", 94, 68, "FB", "GND"),
    r("R3", "150k", "C25755", 106, 68, "FB", "FB_5V"),
    ("JP1", "Jumper:SolderJumper_2_Open", "5V", SJ_OPEN, "", 128, 68, 0,
     {"1": "FB_5V", "2": "GND"}, NOBOM),
    flag(1, 146, 64, "VIN"),
    flag(2, 154, 64, "GND"),
]

NOTES = [
    (14, 14, 2.0, "Buck-boost TPS63802: вход 1,3–5,5 В (запуск от 1,8 В), выход 3,3 В или 5,0 В, до 2 А"),
    (14, 18, 1.27,
     "Ядро — как на прежней плате автора: L1 0,47 мкГн, C1 22 мкФ на входе, делитель R1/R2 510 к / 91 к.\n"
     "Vout = 0,5 В × (1 + R1 / R2): JP1 разомкнута — 3,30 В; JP1 запаяна (R3 150 к ‖ R2 = 56,6 к) — 5,00 В.\n"
     "C2 + C3: 2 × 22 мкФ — керамика 10 В 0603: при 5 В остаётся ≈ 6–7 мкФ каждая, а нужно ≥ 7 мкФ действующей ёмкости в сумме.\n"
     "EN: R4 1 МОм к VIN — включён по умолчанию; 0 на выводе EN разъёма J1 выключает (порог ≈ 1,0–1,1 В).\n"
     "MODE на земле — режим экономии (PFM) на малых токах. PG — открытый сток, подтяжка снаружи.\n"
     "Вход не выше 5,5 В (предел микросхемы 6 В): от USB 5 В — только с защитой от выбросов на входе."),
    (14, 84, 1.27,
     "Предел тока зависит от входа: 2 А — при Vin ≥ 2,3 В и выходе 3,3 В; при выходе 5 В от 3,0 В ток меньше\n"
     "(ток ключа ограничен) — сверить с графиками даташита SLVSEU9 перед применением."),
]
