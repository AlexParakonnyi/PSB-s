"""ssr-ac-16a: one zero-cross triac switch for 110-120 V AC loads up to 1 kW (8.3 A): lamps with ballast.

IN (3.3 V, active high) -> AO3400A -> LED of MOC3063 (zero-cross optotriac) -> BTA24-800BW, insulated TO-220
on a heatsink.  Fuse, varistor and RC snubber on board, NTC next to the heatsink for the controller.
Mains rules: docs/architecture.md section 4, docs/certification-canada.md section 7.
"""
from kit import LIB, R0603, R0805, R1206, TP15, TPX, NOBOM, SIDE, FET, flag, r

NAME = "ssr-ac-16a"
TITLE = "ssr-ac-16a: канал сети 110–120 В до 1 кВт, включение в нуле"
REV = "0.3"
DATE = "2026-12-19"
SOURCE = "Расчёты — docs/architecture.md, разделы 3.3 и 4; сертификация — docs/certification-canada.md"

HDR4 = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"
TB2 = f"{LIB}:TerminalBlock_Kefa_KF128-7.5-2P_P7.50mm"
TB_LCSC = "C474954"                                    # KF128-7.5-2P, 450 V 24 A, 5.1 mm between pads
OPTO_FP = "Package_DIP:SMDIP-6_W9.53mm_Clearance8mm"   # 8 mm between the pad rows
X2_FP = "Capacitor_THT:C_Rect_L10.0mm_W4.0mm_P7.50mm_MKS4"
LED_FP = "LED_SMD:LED_0603_1608Metric"
IC = {"ref_at": (0, -8.0, None), "val_at": (0, 8.0, None)}
Y = 48

PARTS = [
    # ---- low-voltage side -------------------------------------------------------------------------------
    ("J1", "Connector_Generic:Conn_01x04", "CTRL", HDR4, "", 20, 52, 0,
     {"1": "VCC", "2": "IN", "3": "TEMP", "4": "GND"}, NOBOM),
    ("TP1", "Connector:TestPoint", "VCC", TP15, "", 20, 70, 0, {"1": "VCC"}, TPX),
    ("TP2", "Connector:TestPoint", "IN", TP15, "", 26, 70, 0, {"1": "IN"}, TPX),
    ("TP3", "Connector:TestPoint", "TEMP", TP15, "", 32, 70, 0, {"1": "TEMP"}, TPX),
    ("TP4", "Connector:TestPoint", "GND", TP15, "", 38, 70, 0, {"1": "GND"}, TPX),
    ("TP5", "Connector:TestPoint", "GND", TP15, "", 44, 70, 0, {"1": "GND"}, TPX),
    flag(1, 20, 82, "VCC"),
    flag(2, 28, 82, "GND"),
    ("TH1", "Device:Thermistor_NTC", "10k B3950", R0603, "C2892547", 44, 90, 0,
     {"1": "TEMP", "2": "GND"}, SIDE),
    r("R1", "100", "C25076", 60, Y, "IN", "G"),
    r("R2", "10k", "C25744", 70, Y, "G", "GND"),
    ("Q1", "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23", "C20917",
     64, Y + 20, 0, {"1": "G", "2": "GND", "3": "K"}, FET),
    r("R3", "180", "C25270", 88, Y, "VCC", "A", fp=R0805),      # 0805: 72 mW at VCC 5 V
    r("R4", "1k", "C11702", 98, Y, "VCC", "LA"),
    ("D1", "Device:LED", "red", LED_FP, "C2286", 98, Y + 16, 90,
     {"1": "K", "2": "LA"}, {"ref_at": (-2.6, -1.0, "left"), "val_at": (-2.6, 1.0, "left")}),
    ("U1", "Relay_SolidState:MOC3063M", "MOC3063S-TA1", OPTO_FP, "C77950", 122, Y + 12, 0,
     {"1": "A", "2": "K", "3": "NC", "4": "GT", "5": "NC", "6": "MA"}, IC),
    # ---- mains side -------------------------------------------------------------------------------------
    r("R5", "220", "C17957", 146, Y, "MA", "LOAD", fp=R1206),
    r("R6", "330", "C17630", 156, Y, "GT", "L_F", fp=R0805),
    ("Q2", "Triac_Thyristor:BTA16-600BW", "BTA24-800BWRG", "Package_TO_SOT_THT:TO-220-3_Vertical", "C15293",
     172, Y + 14, 0, {"1": "L_F", "2": "LOAD", "3": "GT"}, FET),
    # 2512 1 W: takes the charging pulse of the X2 capacitor at switch-on at the mains peak
    r("R7", "100 1W", "C35218", 198, Y, "LOAD", "SN", fp="Resistor_SMD:R_2512_6332Metric"),
    ("C1", "Device:C", "10nF X2 310V", X2_FP, "C2693738", 198, Y + 16, 0,
     {"1": "SN", "2": "L_F"}, SIDE),
    ("J3", "Connector:Screw_Terminal_01x02", "LOAD", TB2, TB_LCSC, 214, Y + 8, 0,
     {"1": "LOAD", "2": "N"}, {}),
    # ---- mains input: fuse first, varistor after the fuse -------------------------------------------------
    ("J2", "Connector:Screw_Terminal_01x02", "AC IN", TB2, TB_LCSC, 150, 96, 0,
     {"1": "N", "2": "L"}, {}),                       # pin order: N of both terminals side by side on the board
    ("F1", "Device:Fuse", "F8A 250V 5x20", f"{LIB}:Fuseholder_5x20mm_XFCN_BLX-A_P22.30mm", "C41371862", 170, 96, 90,
     {"1": "L", "2": "L_F"}, {}),
    ("RV1", "Device:Varistor", "14D241K", "Varistor:RV_Disc_D15.5mm_W4.6mm_P7.5mm", "C49072887", 186, 96, 0,
     {"1": "L_F", "2": "N"}, SIDE),
]

NOTES = [
    (14, 14, 2.0, "ssr-ac-16a: ключ сети 110–120 В на симисторе, до 1 кВт (8,3 А) — лампы с балластом"),
    (14, 18, 1.27,
     "Вход IN: логика 3,3 В, высокий — включено; 10 кОм к земле: при перезагрузке контроллера выключено. VCC = 3,3–5 В.\n"
     "Ток светодиода оптопары: (VCC − 1,3 В) / 180 Ом = 11 мА при 3,3 В и 20 мА при 5 В (MOC3063: порог 5 мА, рабочий 7,5–30 мА).\n"
     "MOC3063 включает симистор только вблизи нуля сети. R5 220 Ом: пик тока оптопары ≤ 0,85 А при 132 В (предел 1 А).\n"
     "Q2 BTA24-800BW: 25 А, 800 В, изолированный фланец, ток управления до 50 мА. На радиаторе не хуже 5 К/Вт (потери ≈ 8 Вт при 8,3 А).\n"
     "Минимальная нагрузка ≈ 10–15 Вт — светодиодным лампам не подходит. TH1 — датчик 10 кОм на выводе TEMP (подтяжка — на стороне контроллера).\n"
     "TH1 стоит в низковольтной зоне: не ближе 8 мм к радиатору, Q2 и сетевым дорожкам — меряет воздух у радиатора.\n"
     "Для точного замера — выносной датчик в изолированном наконечнике на те же площадки."),
    (140, 27, 1.6, "СЕТЬ 110–120 В — ОПАСНОЕ НАПРЯЖЕНИЕ"),
    (140, 30, 1.27,
     "Всё правее оптопары U1 — сетевая зона. Зазор до низковольтной части ≥ 8 мм, под оптопарой прорезь.\n"
     "Между L и N ≥ 3,2 мм (кроме выводов самого симистора — там шаг корпуса).\n"
     "Дорожки под 10 А. Тестовых площадок в сетевой зоне нет."),
    (14, 104, 1.27,
     "Нагрузка: клемма LOAD — фаза через симистор, N — нейтраль (проходная). F1 — первым после ввода, RV1 — после него.\n"
     "F1 — держатель 5 × 20 мм; предохранитель быстрый керамический: 8 А (Littelfuse 0216008, C178851) — до 700 Вт, защищает симистор;\n"
     "10 А (0216010, C142735) — до 1 кВт; по данным проверки I²t 154 А²с — меньше 340 А²с симистора, то есть тоже защищает (сверить с даташитом Littelfuse). Вставляется вручную.\n"
     "Q2 с радиатором ставится вручную: сначала прикрутить к радиатору, потом паять. Остальное паяет JLC.\n"
     "Детали сетевой зоны — только с файлом UL/CSA; проверить по каждой позиции до заказа."),
]
