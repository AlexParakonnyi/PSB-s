"""charger-1s-usb: 1-cell Li-ion charger from USB-C 5 V, up to 2 A, with power path (load runs while charging).

BQ25616 (TI): standalone 1.5 MHz buck charger, NVDC power path - the load is fed from SYS, not from the cell.
Cell protection DW01A + FS8205A in the cell minus, fuse F1 and reverse-cell P-FET Q2 in the cell plus, USB ESD array U3.  Values checked against TI SLUSDF7A (docs/architecture.md, 6).
"""
from kit import LIB, C0603, C0805, R0603, HDR3, TP15, TPX, NOBOM, SIDE, c, flag, r

NAME = "charger-1s-usb"
TITLE = "charger-1s-usb: зарядка 1S от USB-C 5 В, до 2 А"
REV = "0.5"
DATE = "2026-12-19"
SOURCE = "Расчёты — docs/architecture.md, раздел 6; даташит TI SLUSDF7A (BQ25616)"

HDR6 = "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical"
XH4 = "Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical"
QFN24 = "Package_DFN_QFN:Texas_RTW_WQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm"      # heat vias 0.6 / 0.3 are in board.py (the KiCad variant has 0.2 mm holes)
SOT236 = "Package_TO_SOT_SMD:SOT-23-6"
LED_FP = "LED_SMD:LED_0603_1608Metric"
LEDX = {"ref_at": (-2.6, -1.0, "left"), "val_at": (-2.6, 1.0, "left")}
IC = {"ref_at": (0, -22.0, None), "val_at": (0, 22.0, None)}
IC6 = {"ref_at": (0, -8.0, None), "val_at": (0, 8.0, None)}

PARTS = [
    # ---- USB-C input ------------------------------------------------------------------------------------
    ("J1", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", f"{LIB}:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
     "C165948", 26, 56, 0,
     {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "SH": "GND",
      "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
      "A5": "CC1", "B5": "CC2", "A6": "DP", "B6": "DP", "A7": "DM", "B7": "DM",
      "A8": "NC", "B8": "NC"}, {"ref_at": (0, -22.0, None), "val_at": (0, -20.0, None)}),
    r("R1", "5.1k", "C25905", 52, 44, "CC1", "GND"),
    r("R2", "5.1k", "C25905", 60, 44, "CC2", "GND"),
    c("C1", "1uF 25V", "C52923", 70, 44, "VBUS", "GND"),
    ("U3", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", SOT236, "C2687116", 60, 68, 0,
     {"1": "DP", "2": "GND", "3": "DM", "4": "DM", "5": "VBUS", "6": "DP"},
     {**IC6, "ref_at": (4, -4, "left"), "val_at": (4, 5, "left")}),
    # ---- charger ------------------------------------------------------------------------------------------
    ("U1", f"{LIB}:BQ25616RTWR", "BQ25616RTWR", QFN24, "C2866447", 104, 62, 0,
     {"1": "VBUS", "2": "NC", "3": "DP", "4": "DM", "5": "STAT", "6": "GND", "7": "PG", "8": "ILIM",
      "9": "CE", "10": "ICHG", "11": "TS", "12": "NC", "13": "BAT", "14": "BAT", "15": "SYS", "16": "SYS",
      "17": "GND", "18": "GND", "19": "SW", "20": "SW", "21": "BTST", "22": "REGN", "23": "PMID",
      "24": "VBUS", "25": "GND"}, IC),
    c("C2", "10uF 25V", "C89831", 128, 44, "PMID", "GND", fp=C0805),
    c("C3", "1nF", "C1523", 140, 44, "PMID", "GND"),
    c("C10", "10uF 25V", "C89831", 222, 44, "PMID", "GND", fp=C0805),      # PMID >= 10 uF under DC bias
    c("C4", "4.7uF 16V", "C19666", 150, 44, "REGN", "GND", fp=C0603),
    c("C5", "47nF 50V", "C272875", 162, 44, "BTST", "SW"),
    ("L1", "Device:L", "1uH 4A", "Inductor_SMD:L_Sunlord_SWPA4030S", "C42193", 174, 44, 0,
     {"1": "SW", "2": "SYS"}, SIDE),
    c("C6", "22uF 10V", "C29277", 186, 44, "SYS", "GND", fp=C0805),
    c("C7", "22uF 10V", "C29277", 198, 44, "SYS", "GND", fp=C0805),
    c("C8", "22uF 10V", "C29277", 210, 44, "BAT", "GND", fp=C0805),
    # ---- programming ----------------------------------------------------------------------------------------
    r("R3", "340", "C185424", 136, 66, "ICHG", "GND"),
    r("R4", "180", "C38941", 146, 66, "ILIM", "GND"),
    r("R5", "10k", "C25744", 156, 66, "CE", "GND"),
    r("R6", "5.36k", "C93751", 168, 66, "REGN", "TS"),
    r("R7", "31.6k", "C11463", 178, 66, "TS", "GND"),
    # TH1 is not fitted: on the board it measures the board, not the cell (external NTC on J2.2 / J2.3)
    ("TH1", "Device:Thermistor_NTC", "DNP 10k B3435", R0603, "", 187, 66, 0,
     {"1": "TS", "2": "GND"}, {"side": True, "bom": False}),
    # ---- status ----------------------------------------------------------------------------------------------
    r("R8", "2.2k", "C25879", 136, 88, "REGN", "LS"),
    ("D1", "Device:LED", "red CHG", LED_FP, "C2286", 136, 102, 90, {"1": "STAT", "2": "LS"}, LEDX),
    r("R9", "2.2k", "C25879", 152, 88, "REGN", "LP"),
    ("D2", "Device:LED", "green PG", LED_FP, "C12624", 152, 102, 90, {"1": "PG", "2": "LP"}, LEDX),
    # ---- cell protection (in the cell minus) -----------------------------------------------------------------
    # external NTC returns to board ground (pin 3), not to the cell minus: BM floats on the protection FET drop
    ("J2", "Connector_Generic:Conn_01x04", "BATTERY", XH4, "C144395", 26, 104, 0,
     {"1": "BATP", "2": "TS", "3": "GND", "4": "BM"}, {}),
    ("F1", "Device:Fuse", "5A 0466005", "Fuse:Fuse_1206_3216Metric", "C57525", 36, 96, 0,
     {"1": "BATP", "2": "BATF"}, SIDE),
    # reverse-cell protection: P-FET in the cell plus, gate to ground.  Reversed cell: BAT can only fall to GND - 0.6 V
    # (U1 substrate diode), so Vgs > 0 and the body diode is reversed - no current.  Normal: Vgs = -Vcell, 27 mOhm.
    ("Q2", "Transistor_FET:AO3401A", "DMP2035U", "Package_TO_SOT_SMD:SOT-23", "C110499", 36, 112, 0,
     {"1": "GND", "2": "BAT", "3": "BATF"}, {"ref_at": (5.0, -1.0, "left"), "val_at": (5.0, 1.0, "left")}),
    r("R10", "100", "C25076", 50, 96, "BAT", "VDD_P"),
    c("C9", "100nF 50V", "C307331", 60, 96, "VDD_P", "BM"),
    ("U2", "Battery_Management:DW01A", "DW01A", SOT236, "C351410", 78, 104, 0,
     {"1": "OD", "2": "CS", "3": "OC", "4": "NC", "5": "VDD_P", "6": "BM"},
     {"ref_at": (-4.0, -9.0, None), "val_at": (4.0, -9.0, None)}),
    r("R11", "1k", "C11702", 96, 96, "CS", "GND"),
    ("Q1", f"{LIB}:FS8205A", "FS8205A", SOT236, "C2830320", 110, 108, 0,
     {"1": "BM", "2": "DD", "3": "GND", "4": "OC", "5": "DD", "6": "OD"}, IC6),
    flag(1, 50, 114, "VDD_P"),
    flag(2, 58, 114, "BM"),
    # ---- outputs -------------------------------------------------------------------------------------------
    ("J3", "Connector_Generic:Conn_01x03", "OUT", HDR3, "", 212, 66, 0,
     {"1": "VBUS", "2": "SYS", "3": "GND"}, NOBOM),
    ("J4", "Connector_Generic:Conn_01x06", "CTRL", HDR6, "", 212, 86, 0,
     {"1": "CE", "2": "PG", "3": "STAT", "4": "DP", "5": "DM", "6": "GND"}, NOBOM),
    ("TP1", "Connector:TestPoint", "VBUS", TP15, "", 170, 92, 0, {"1": "VBUS"}, TPX),
    ("TP2", "Connector:TestPoint", "SYS", TP15, "", 176, 92, 0, {"1": "SYS"}, TPX),
    ("TP3", "Connector:TestPoint", "BAT", TP15, "", 182, 92, 0, {"1": "BAT"}, TPX),
    ("TP4", "Connector:TestPoint", "REGN", TP15, "", 188, 92, 0, {"1": "REGN"}, TPX),
    ("TP5", "Connector:TestPoint", "GND", TP15, "", 194, 92, 0, {"1": "GND"}, TPX),
    ("TP6", "Connector:TestPoint", "GND", TP15, "", 200, 92, 0, {"1": "GND"}, TPX),
    ("TP7", "Connector:TestPoint", "BM", TP15, "", 164, 92, 0, {"1": "BM"}, TPX),
]

NOTES = [
    (14, 14, 2.0, "charger-1s-usb: зарядка одной ячейки Li-ion от USB-C 5 В, до 2 А, нагрузка работает во время зарядки"),
    (14, 18, 1.27,
     "Нагрузку подключать к SYS (3,5–4,4 В), не к аккумулятору: зарядник сам делит ток источника между нагрузкой и ячейкой.\n"
     "Ток заряда: I = 677 / R3. 340 Ом — 2,0 А; 453 Ом — 1,5 А; 680 Ом — 1,0 А; 1,37 кОм — 0,5 А. Не больше 0,5 C ячейки. Конец заряда — 5 % тока.\n"
     "Предел входного тока: I = 478 / R4 = 2,66 А (нужен источник на 3 А). От слабого источника ток заряда снижается сам (VBUS держится ≥ 4,3 В).\n"
     "Свободные D+/D− (зарядник только с питанием) — предел 2,66 А по R4; порт компьютера — 0,5 А, порт CDP — 1,5 А, часть нестандартных адаптеров — 1,0 А: 2 А заряда от них не будет.\n"
     "Сигнал CC о токе источника не учитывается.\n"
     "D+/D− идут и на зарядник (определение типа адаптера), и на выход CTRL для контроллера устройства. CE: низкий — заряд разрешён.\n"
     "Датчик температуры обязателен и стоит на ячейке: 10 кОм B3435 между контактами 2 (TS) и 3 (GND) разъёма батареи; заряд при ≈ 0…45 °C.\n"
     "TH1 на плате не ставится: плата при 2 А нагревается на 35–60 °C и останавливала бы заряд. Без датчика заряда нет; для проверки на столе — резистор 10 кОм.\n"
     "Разъём батареи: 1 — плюс, 2 — TS, 3 — земля датчика, 4 — минус ячейки. Датчик к минусу ячейки не подключать."),
    (14, 122, 1.27,
     "Защита ячейки DW01A + FS8205A: перезаряд 4,3 В, переразряд 2,5 В, короткое замыкание. Минус ячейки (BM) — не земля платы.\n"
     "Ток от ячейки — до 2 А гарантированно: порог DW01A 130–170 мВ на двух ключах Q1 (до 2 × 31 мОм) даёт отключение от ≈ 2,4 А (горячая плата — ≈ 1,9 А), обычно ≈ 3,5 А.\n"
     "F1 5 А в плюсе ячейки — на случай отказа защиты. Q2 (p-канал, затвор на земле) — защита от перепутанной полярности ячейки: ток не идёт, плата цела.\n"
     "Q2: 27 мОм при 2 А (≈ 0,1 Вт); ячейку разряженную ниже ≈ 1,5 В плата не зарядит (Q2 не открыт) — такая ячейка всё равно негодна.\n"
     "U3 — защита от статики D+, D− и VBUS разъёма USB.\n"
     "D1 (красный) горит — идёт заряд, мигает — ошибка; D2 (зелёный) — питание от USB в норме. Напряжение заряда 4,2 В (вывод VSET свободен).\n"
     "Только 5 В на входе: без согласования USB PD источник больше не даст. Вывод OTG на земле — обратного питания в USB нет.\n"
     "После глубокого разряда ток заряда идёт через диод Q1 до восстановления DW01A (2,5 В или 2,9 В по даташиту). Ячейку 2,5–2,9 В зарядник может сразу заряжать током 2 А\n"
     "  через этот диод (≈ 1,7 Вт на Q1) — проверить на макете с ячейкой 2,5–2,8 В: вывод OD и нагрев Q1."),
]
