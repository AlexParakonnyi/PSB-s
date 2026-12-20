"""charger-2s-usb: 2-cell (2S) Li-ion charger from USB-C 5 V, 1 A into 8.4 V, with cell balancing and 2S protection.

IP2326 (Injoinic): synchronous boost charger, 500 kHz, built-in FETs, 2S/3S by pin (2S here), balancing of the two
cells while charging, QC fast-charge request over D+/D-.  Values from the IP2326 datasheet V1.2 (typical application,
figure 5) and the HY2120 datasheet DS-HY2120-V15 (connection example, section 10).
Protection HY2120-CB + FS8205A in the cell minus; fuse F1 in the cell plus.  docs/architecture.md, 6.
"""
from kit import LIB, C0603, C0805, R0603, R1206, HDR3, TP15, TPX, NOBOM, SIDE, c, flag, r

NAME = "charger-2s-usb"
TITLE = "charger-2s-usb: зарядка 2S от USB-C, 1 А, с балансировкой"
REV = "0.1"
DATE = "2026-12-20"
PAPER = "A3"
SOURCE = "Даташиты IP2326 V1.2 (рис. 5), HY2120 DS-HY2120-V15 (разд. 10); architecture.md, разд. 6"

HDR4 = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"
XH5 = "Connector_JST:JST_XH_B5B-XH-A_1x05_P2.50mm_Vertical"
TB2 = f"{LIB}:TerminalBlock_Kefa_KF301-5.0-2P_P5.00mm"
QFN24 = f"{LIB}:VQFN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm"     # IP2326 EP 2.5 x 2.5 mm (2.4 min)
SOT236 = "Package_TO_SOT_SMD:SOT-23-6"
LED_FP = "LED_SMD:LED_0603_1608Metric"
LEDX = {"ref_at": (-2.6, -1.0, "left"), "val_at": (-2.6, 1.0, "left")}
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
    # VBUS can rise to 7 V (QC request), so no USBLC6 (VBUS pin 6 V max): a 12 V TVS on VBUS only
    ("D2", "Device:D_Zener", "SMF12A", "Diode_SMD:D_SOD-123F", "C123800", 70, 44, 90,
     {"1": "VBUS", "2": "GND"}, {"ref_at": (3.0, -1.0, "right"), "val_at": (3.0, 1.0, "right")}),
    # ---- boost charger ---------------------------------------------------------------------------------------
    c("C1", "10uF 25V", "C15850", 82, 44, "VBUS", "GND", fp=C0805),
    ("L1", "Device:L", "2.2uH 7.4A", "Inductor_SMD:L_Sunlord_SWPA6045S", "C36500", 94, 44, 0,
     {"1": "VBUS", "2": "SW"}, SIDE),
    r("R3", "0.5", "C45312", 106, 44, "VBUS", "VINS", fp=R0603),
    c("C3", "10uF 25V", "C15850", 118, 44, "VINS", "GND", fp=C0805),
    c("C2", "100nF 50V", "C307331", 130, 44, "BST", "SW"),
    ("U1", f"{LIB}:IP2326", "IP2326", QFN24, "C2832094", 156, 80, 0,
     {"1": "DM", "2": "DP", "3": "NC", "4": "NTC", "5": "STAT", "6": "LED", "7": "TSET", "8": "UV",
      "9": "NC", "10": "NC", "11": "ISET", "12": "EN", "13": "VINS", "14": "BST", "15": "SW", "16": "SW",
      "17": "SW", "18": "GND", "19": "VSYS", "20": "VSYS", "21": "BAT", "22": "BAT", "23": "VBM", "24": "GND",
      "25": "GND"}, {"ref_at": (-10.0, 20.5, None), "val_at": (10.0, 20.5, None)}),
    c("C4", "22uF 25V", "C45783", 186, 44, "VSYS", "GND", fp=C0805),
    c("C5", "22uF 25V", "C45783", 198, 44, "VSYS", "GND", fp=C0805),
    c("C6", "10uF 25V", "C15850", 210, 44, "BAT", "GND", fp=C0805),
    c("C7", "10uF 25V", "C15850", 222, 44, "BAT", "GND", fp=C0805),
    # ---- programming --------------------------------------------------------------------------------------------
    r("R4", "90.9k 1%", "C26989", 140, 112, "ISET", "GND"),           # 90000 / R = 0.99 A
    r("R5", "120k", "C25750", 152, 112, "TSET", "GND"),               # 12 h charge time-out
    r("R6", "120k", "C25750", 164, 112, "UV", "GND"),                 # input regulated at 4.45 V
    r("R8", "82k 1%", "C4142", 188, 112, "NTC", "GND"),               # in parallel with the 100k NTC of the pack
    r("R9", "100k", "C25741", 200, 112, "VINS", "EN"),
    r("R10", "100", "C25076", 212, 112, "LED", "LA"),
    ("D1", "Device:LED", "red CHG", LED_FP, "C2286", 212, 132, 90, {"1": "GND", "2": "LA"}, LEDX),
    # ---- balancing ----------------------------------------------------------------------------------------------
    # ICB = 4.1 V / RCB = 19 mA (datasheet: <= 40 mA, RCB >= 100 Ohm); ~80 mW in R11
    r("R11", "220", "C17957", 228, 112, "BATM", "VBM", fp=R1206),
    c("C8", "100nF 50V", "C307331", 240, 112, "BAT", "VBM"),
    c("C9", "100nF 50V", "C307331", 252, 112, "VBM", "GND"),
    # ---- battery and protection (in the cell minus) ------------------------------------------------------------
    # NTC returns to board ground (pin 5), not to the cell minus: CM floats on the protection FET drop
    ("J2", "Connector_Generic:Conn_01x05", "BATTERY", XH5, "C157991", 26, 118, 0,
     {"1": "BATP", "2": "BATM", "3": "CM", "4": "NTC", "5": "GND"}, {}),
    ("F1", "Device:Fuse", "5A 0466005", "Fuse:Fuse_1206_3216Metric", "C57525", 40, 108, 0,
     {"1": "BATP", "2": "BAT"}, SIDE),
    r("R12", "330", "C25104", 54, 108, "BAT", "VDD_P"),
    c("C10", "100nF 50V", "C307331", 66, 108, "VDD_P", "CM"),
    r("R13", "330", "C25104", 54, 136, "BATM", "VC_P"),
    c("C11", "100nF 50V", "C14663", 66, 136, "VC_P", "CM", fp=C0603),
    ("U2", f"{LIB}:HY2120", "HY2120-CB", SOT236, "C116509", 104, 122, 0,
     {"1": "OD", "2": "OC", "3": "CS", "4": "VC_P", "5": "VDD_P", "6": "CM"},
     {"ref_at": (0, -6.0, None), "val_at": (0, 6.0, None)}),
    r("R14", "2k", "C4109", 126, 108, "CS", "GND"),
    ("Q1", f"{LIB}:FS8205A", "FS8205A", SOT236, "C2830320", 126, 140, 0,
     {"1": "CM", "2": "DD", "3": "GND", "4": "OC", "5": "DD", "6": "OD"}, IC6),
    flag(1, 80, 100, "VDD_P"),
    flag(2, 88, 100, "CM"),
    flag(3, 80, 146, "VC_P"),
    # ---- outputs -------------------------------------------------------------------------------------------
    ("J3", "Connector:Screw_Terminal_01x02", "PACK", TB2, "C474881", 262, 70, 0,
     {"1": "BAT", "2": "GND"}, {}),
    ("J4", "Connector_Generic:Conn_01x04", "CTRL", HDR4, "", 262, 90, 0,
     {"1": "GND", "2": "VBUS", "3": "EN", "4": "STAT"}, NOBOM),
    ("TP1", "Connector:TestPoint", "VBUS", TP15, "", 216, 140, 0, {"1": "VBUS"}, TPX),
    ("TP2", "Connector:TestPoint", "VSYS", TP15, "", 222, 140, 0, {"1": "VSYS"}, TPX),
    ("TP3", "Connector:TestPoint", "BAT", TP15, "", 228, 140, 0, {"1": "BAT"}, TPX),
    ("TP4", "Connector:TestPoint", "BATM", TP15, "", 234, 140, 0, {"1": "BATM"}, TPX),
    ("TP5", "Connector:TestPoint", "CM", TP15, "", 240, 140, 0, {"1": "CM"}, TPX),
    ("TP6", "Connector:TestPoint", "GND", TP15, "", 246, 140, 0, {"1": "GND"}, TPX),
]

NOTES = [
    (14, 14, 2.0, "charger-2s-usb: зарядка двух последовательных ячеек Li-ion от USB-C, 1 А в 8,4 В, с балансировкой"),
    (14, 18, 1.27,
     "Повышающий зарядник IP2326: 5 В → 8,4 В. Ток заряда I = 90 000 / R4: 90,9 кОм — 1,0 А; 75 кОм — 1,2 А; 60 кОм — 1,5 А (только от источника 5 В / 3 А).\n"
     "При 1 А из USB берётся ≈ 1,9 А при 5 В. Слабый источник: IP2326 сам снижает ток, держа вход не ниже 4,45 В (R6 120 кОм).\n"
     "D+/D− подключены к IP2326: при заряженной на 6,2–7,8 В сборке он просит у адаптера QC 5,4–7 В. Без QC заряд идёт от 5 В. Порог отключения входа — 8,75 В.\n"
     "Конечное напряжение 8,4 В (VSET свободен; резистор VSET–GND 120 кОм дал бы 8,3 В, 68 кОм — 8,2 В). Конец заряда — ток ниже 200–300 мА. Время заряда ограничено 12 ч (R5).\n"
     "Балансировка: при 4,1 В на ячейке IP2326 отводит ≈ 19 мА через R11 — выравнивает только небольшой разбаланс.\n"
     "Датчик температуры обязателен: NTC 100 кОм B4100 на ячейке, разъём батареи контакты 4 и 5; заряд при 0…45 °C, при 45…55 °C — половина тока.\n"
     "Без датчика заряда нет (R8 один даёт «холодно»); для проверки на столе — резистор 100 кОм вместо датчика.\n"
     "Разъём батареи: 1 — плюс сборки, 2 — средняя точка, 3 — минус сборки, 4 — NTC, 5 — земля датчика. Датчик к минусу сборки не подключать."),
    (14, 158, 1.27,
     "Защита HY2120-CB + FS8205A: перезаряд 4,28 В, переразряд 2,9 В на любой ячейке, ток разряда (200 мВ), короткое замыкание. Минус сборки (CM) — не земля платы.\n"
     "Ток нагрузки — до 3 А длительно: отключение при 200 ± 30 мВ на двух ключах Q1 (≈ 35 мОм, горячие ≈ 50 мОм) — от ≈ 3,4 А до ≈ 6 А.\n"
     "F1 5 А в плюсе сборки — на случай отказа защиты. Защиты от перепутанной полярности сборки нет.\n"
     "D2 — защита VBUS от выбросов (12 В). D+/D− без защиты от статики (у IP2326 — 4 кВ).\n"
     "D1 горит — идёт заряд, гаснет — заряжено, мигает — ошибка. STAT: низкий — предзаряд, высокий — основной заряд. EN: низкий — заряд выключен."),
]
