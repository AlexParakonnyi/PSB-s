"""ssr-ac-2ch: two zero-cross triac switches for 110-120 V AC loads up to 1 A per channel (fans).

Per channel: IN (3.3 V, active high) -> AO3400A -> LED of MOC3063 (zero-cross optotriac) -> BTA08-600SW triac
in insulated TO-220AB (UL file E81734; the earlier ACST410 in DPAK has no UL file).  One fuse and one varistor for the board, an RC snubber per channel.  Replaces the G3MB-202P module.
Mains rules: docs/architecture.md section 4, docs/certification-canada.md section 7.
"""
from kit import LIB, R0603, R0805, R1206, TP15, TPX, NOBOM, SIDE, FET, flag, r

NAME = "ssr-ac-2ch"
TITLE = "ssr-ac-2ch: 2 канала сети 110–120 В, до 1 А"
REV = "0.2"
DATE = "2026-12-08"
SOURCE = "Расчёты — docs/architecture.md, разделы 3.2 и 4; сертификация — docs/certification-canada.md"

HDR4 = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"
TB2 = f"{LIB}:TerminalBlock_Kefa_KF128-7.5-2P_P7.50mm"
TB_LCSC = "C474954"                                   # KF128-7.5-2P, 450 V 24 A, 5.1 mm between pads
OPTO_FP = "Package_DIP:SMDIP-6_W9.53mm_Clearance8mm"   # 8 mm between the pad rows
TO220 = "Package_TO_SOT_THT:TO-220-3_Vertical"
X2_FP = "Capacitor_THT:C_Rect_L10.0mm_W4.0mm_P7.50mm_MKS4"
LED_FP = "LED_SMD:LED_0603_1608Metric"
IC = {"ref_at": (0, -8.0, None), "val_at": (0, 8.0, None)}

PARTS = [
    # ---- low-voltage side -------------------------------------------------------------------------------
    ("J1", "Connector_Generic:Conn_01x04", "CTRL", HDR4, "", 20, 52, 0,
     {"1": "VCC", "2": "IN1", "3": "IN2", "4": "GND"}, NOBOM),
    ("TP1", "Connector:TestPoint", "VCC", TP15, "", 20, 70, 0, {"1": "VCC"}, TPX),
    ("TP2", "Connector:TestPoint", "IN1", TP15, "", 26, 70, 0, {"1": "IN1"}, TPX),
    ("TP3", "Connector:TestPoint", "IN2", TP15, "", 32, 70, 0, {"1": "IN2"}, TPX),
    ("TP4", "Connector:TestPoint", "GND", TP15, "", 38, 70, 0, {"1": "GND"}, TPX),
    ("TP5", "Connector:TestPoint", "GND", TP15, "", 44, 70, 0, {"1": "GND"}, TPX),
    flag(1, 20, 82, "VCC"),
    flag(2, 28, 82, "GND"),
    # ---- mains input: fuse first, varistor after the fuse -------------------------------------------------
    ("J2", "Connector:Screw_Terminal_01x02", "AC IN", TB2, TB_LCSC, 150, 118, 0,
     {"1": "L", "2": "N"}, {}),
    ("F1", "Device:Fuse", "F2,5A 250V 5x20", f"{LIB}:Fuseholder_5x20mm_XFCN_BLX-A_P22.30mm", "C41371862", 170, 118, 90,
     {"1": "L", "2": "L_F"}, {}),
    ("RV1", "Device:Varistor", "10D241K", "Varistor:RV_Disc_D12mm_W4.6mm_P7.5mm", "C55213392", 186, 118, 0,
     {"1": "L_F", "2": "N"}, SIDE),
]

for k in range(2):
    n = k + 1
    y = 44 + k * 40
    b = 10 * k                                         # reference offset: channel 1 -> R1.., channel 2 -> R11..
    PARTS += [
        r(f"R{b + 1}", "100", "C25076", 60, y, f"IN{n}", f"G{n}"),
        r(f"R{b + 2}", "100k", "C25741", 70, y, f"G{n}", "GND"),
        (f"Q{n}", "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23", "C20917",
         64, y + 20, 0, {"1": f"G{n}", "2": "GND", "3": f"K{n}"}, FET),
        r(f"R{b + 3}", "180", "C25270", 88, y, "VCC", f"A{n}", fp=R0805),      # 0805: 72 mW at VCC 5 V
        r(f"R{b + 4}", "1k", "C11702", 98, y, "VCC", f"LA{n}"),
        (f"D{n}", "Device:LED", "red", LED_FP, "C2286", 98, y + 16, 90,
         {"1": f"K{n}", "2": f"LA{n}"}, {"ref_at": (-2.6, -1.0, "left"), "val_at": (-2.6, 1.0, "left")}),
        (f"U{n}", "Relay_SolidState:MOC3063M", "MOC3063S-TA1", OPTO_FP, "C77950", 122, y + 12, 0,
         {"1": f"A{n}", "2": f"K{n}", "3": "NC", "4": f"GT{n}", "5": "NC", "6": f"MA{n}"}, IC),
        # ---- mains side ---------------------------------------------------------------------------------
        r(f"R{b + 5}", "360", "C17932", 146, y, f"MA{n}", f"LOAD{n}", fp=R1206),
        r(f"R{b + 6}", "330", "C17630", 156, y, f"GT{n}", "L_F", fp=R0805),
        (f"Q{n + 2}", "Triac_Thyristor:BTA16-600BW", "BTA08-600SWRG", TO220, "C153058",
         172, y + 14, 0, {"1": "L_F", "2": f"LOAD{n}", "3": f"GT{n}"}, FET),
        # 2512 1 W: takes the charging pulse of the X2 capacitor at switch-on at the mains peak
        r(f"R{b + 7}", "100 1W", "C35218", 198, y, f"LOAD{n}", f"SN{n}", fp="Resistor_SMD:R_2512_6332Metric"),
        (f"C{n}", "Device:C", "10nF X2 310V", X2_FP, "C2693738", 198, y + 16, 0,
         {"1": f"SN{n}", "2": "L_F"}, SIDE),
        (f"J{n + 2}", "Connector:Screw_Terminal_01x02", f"LOAD{n}", TB2, TB_LCSC, 214, y + 8, 0,
         {"1": f"LOAD{n}", "2": "N"}, {}),
    ]

NOTES = [
    (14, 14, 2.0, "ssr-ac-2ch: 2 ключа сети 110–120 В на симисторах, до 1 А на канал (вентиляторы)"),
    (14, 18, 1.27,
     "Вход IN1, IN2: логика 3,3 В, высокий — включено; 100 кОм к земле: при перезагрузке контроллера выключено. VCC = 3,3–5 В.\n"
     "Ток светодиода оптопары: (VCC − 1,3 В) / 180 Ом = 11 мА при 3,3 В и 20 мА при 5 В (MOC3063: порог 5 мА, рабочий 7,5–30 мА). D1, D2 — индикация.\n"
     "MOC3063 включает симистор только вблизи нуля сети: помех мало, фазового регулирования нет.\n"
     "Q3, Q4 BTA08-600SW (ST): 8 А, 600 В, изолированный TO-220AB с файлом UL E81734, ток управления 10 мА; потери ≈ 0,9 Вт на канал при 1 А — стоит вертикально без радиатора.\n"
     "Встроенной защиты от перенапряжения нет: её дают варистор RV1 и RC-цепи. Индуктивную нагрузку (моторы вентиляторов) проверить на макете.\n"
     "Минимальная нагрузка ≈ 5 Вт (ток включения симистора до 30 мА). R6, R16 330 Ом — от ложного включения по помехе.\n"
     "F1 — общий на плату, RV1 — после предохранителя. R7 + C1, R17 + C2 — RC-цепи: защищают оптопары от помех (утечка ≈ 0,45 мА при 120 В)."),
    (140, 27, 1.6, "СЕТЬ 110–120 В — ОПАСНОЕ НАПРЯЖЕНИЕ"),
    (140, 30, 1.27,
     "Всё правее оптопар U1, U2 — сетевая зона. Зазор до низковольтной части ≥ 8 мм, под оптопарами прорезь.\n"
     "Между L, N и каналами ≥ 3,2 мм (кроме выводов самих симисторов — там шаг корпуса).\n"
     "Тестовых площадок в сетевой зоне нет."),
    (14, 124, 1.27,
     "F1 — держатель 5 × 20 мм; предохранитель быстрый керамический 2,5 А (Littelfuse 021602.5MXP, C142770): защищает симисторы с запасом (I²t 3,7 против ≈ 36 А²с),\n"
     "отключает до 1,5 кА; суммарная нагрузка двух каналов до ≈ 1,9 А. Вставляется вручную.\n"
     "Нагрузка: клемма LOADn — фаза через симистор, N — нейтраль (проходная).\n"
     "Детали сетевой зоны — только с файлом UL/CSA; проверить по каждой позиции до заказа."),
]
