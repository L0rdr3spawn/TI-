"""MR-1 handheld multi-radio board: single source of truth for schematic and PCB.

Game-Boy sized (90 x 148 mm) carrier for a Raspberry Pi Compute Module 4 with display, buttons,
battery, USB hub, a USB HID emulator (RP2040) and several radios with detachable SMA antennas.

Every part: ref, symbol, value, footprint, {pin: net}, schematic block, PCB placement.
PCB placement is either (x, y, rot) in mm (front view) or ("near", ref) for automatic placement.
"""
from cm4_pins import CM4_PINS
from kisch import make_box_symbol

BOARD_W, BOARD_H = 96.0, 148.0
XOFF = 3.0   # explicit x coordinates below were drawn for a 90 mm board; shifted to stay centred

R = "Resistor_SMD:R_0603_1608Metric"
C = "Capacitor_SMD:C_0603_1608Metric"
CB = "Capacitor_SMD:C_0805_2012Metric"
UFL = "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical"
SMA = "Connector_Coaxial:SMA_Samtec_SMA-J-P-X-ST-EM1_EdgeMount"
SOT5 = "Package_TO_SOT_SMD:SOT-23-5"
SOT3 = "Package_TO_SOT_SMD:SOT-23"
USBC = "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12"
BTN = "Button_Switch_SMD:SW_SPST_PTS645"
XTAL = "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm"

# --- Raspberry Pi GPIO map (BCM numbers) ------------------------------------------------------
GPIO = {
    2: "SDA", 3: "SCL", 4: "GNSS_PPS", 5: "RP_SWCLK", 6: "RP_SWDIO", 7: "LORA2_CS", 8: "EPD_CS",
    10: "MOSI", 11: "SCK", 12: "LORA_RST", 13: "IR_TX", 14: "UART_PI2RP", 15: "UART_RP2PI",
    16: "LORA_CS", 17: "EPD_BUSY", 18: "LORA2_DIO0", 19: "L_MISO", 20: "L_MOSI", 21: "L_SCK",
    22: "LORA_DIO1", 23: "IR_RX", 24: "EPD_RST", 25: "EPD_DC", 26: "LORA_BUSY", 27: "BTN_INT",
}
CM4_SIGNALS = {
    "Ethernet_Pair0_P": "ETH0_P", "Ethernet_Pair0_N": "ETH0_N", "Ethernet_Pair1_P": "ETH1_P",
    "Ethernet_Pair1_N": "ETH1_N", "Ethernet_Pair2_P": "ETH2_P", "Ethernet_Pair2_N": "ETH2_N",
    "Ethernet_Pair3_P": "ETH3_P", "Ethernet_Pair3_N": "ETH3_N",
    "Ethernet_nLED2": "ETH_LED2", "Ethernet_nLED3": "ETH_LED3", "Pi_nLED_Activity": "PI_ACT", "RUN_PG": "PI_RUN",
    "SD_CLK": "SD_CLK", "SD_CMD": "SD_CMD", "SD_DAT0": "SD_D0", "SD_DAT1": "SD_D1", "SD_DAT2": "SD_D2",
    "SD_DAT3": "SD_D3", "SD_PWR_ON": "SD_PWR_ON", "USB_N": "USB_N", "USB_P": "USB_P",
    "+5V": "+5V", "GND": "GND", "GPIO_VREF": "CM4_3V3", "CM4_3.3V_Out_1": "CM4_3V3",
    "CM4_3.3V_Out_2": "CM4_3V3",
}
CM4_NETS = {}
for _n, _name in CM4_PINS.items():
    if _name.startswith("GPIO") and _name[4:].isdigit():
        CM4_NETS[str(_n)] = GPIO.get(int(_name[4:]))
    else:
        CM4_NETS[str(_n)] = CM4_SIGNALS.get(_name)

# --- custom symbols -------------------------------------------------------------------------
_io = "bidirectional"


def _cm4_symbol():
    used, other, gnd, pwr = [], [], [], []
    for n in sorted(CM4_PINS):
        name = CM4_PINS[n]
        if name == "GND":
            gnd.append((str(n), "GND", "power_in"))
        elif name == "+5V":
            pwr.append((str(n), "+5V", "power_in"))
        elif CM4_NETS[str(n)]:
            used.append((str(n), name, "passive"))
        else:
            other.append((str(n), name, "passive"))
    return make_box_symbol("multiradio:RaspberryPi_CM4", "U", left=used, right=other, top=pwr, bottom=gnd,
                           width=101.6, footprint="multiradio:RaspberryPi_CM4")


CUSTOM = {
    "multiradio:RaspberryPi_CM4": _cm4_symbol(),
    "multiradio:ESP32-C5-WROOM-1U": make_box_symbol(
        "multiradio:ESP32-C5-WROOM-1U", "U",
        left=[("3", "EN", "input"), None,
              ("13", "IO13/USB_D-", _io), ("14", "IO14/USB_D+", _io), None,
              ("25", "TXD0/IO11", _io), ("24", "RXD0/IO12", _io), None,
              ("15", "IO28/BOOT", _io), ("18", "IO27", _io), ("27", "IO26", _io), ("26", "IO25", _io),
              None, ("20", "NC", "no_connect"), ("22", "NC", "no_connect"), ("31", "ANT2", "no_connect")],
        right=[("6", "IO0", _io), ("7", "IO1", _io), ("4", "IO2/MTMS", _io), ("5", "IO3/MTDI", _io),
               ("17", "IO4/MTCK", _io), ("16", "IO5/MTDO", _io), ("8", "IO6", _io), ("9", "IO7", _io),
               ("10", "IO8", _io), ("11", "IO9", _io), ("12", "IO10", _io), ("19", "IO15", _io),
               ("21", "IO23", _io), ("23", "IO24", _io)],
        top=[("2", "3V3", "power_in")],
        bottom=[("1", "GND", "power_in"), ("28", "GND", "power_in"), ("29", "EPAD", "power_in"),
                ("30", "GND", "power_in"), ("32", "GND", "power_in")],
        footprint="multiradio:ESP32-C5-WROOM-1U"),
    "multiradio:Ra-01SH": make_box_symbol(
        "multiradio:Ra-01SH", "U",
        left=[("15", "NSS", "input"), ("12", "SCK", "input"), ("14", "MOSI", "input"),
              ("13", "MISO", "output"), None, ("4", "RESET", "input")],
        right=[("1", "ANT", "passive"), None, ("10", "BUSY", "output"), ("6", "DIO1", _io),
               ("7", "DIO2", _io), ("8", "DIO3", _io), ("5", "TXEN", "input"),
               ("11", "RXEN", "input")],
        top=[("3", "3V3", "power_in")],
        bottom=[("2", "GND", "power_in"), ("9", "GND", "power_in"), ("16", "GND", "power_in")],
        footprint="RF_Module:Ai-Thinker-Ra-01-LoRa"),
}

PARTS = []


def P(ref, sym, value, fp, nets, block, pcb, side="F"):
    PARTS.append(dict(ref=ref, sym=sym, value=value, fp=fp, nets=nets, block=block, pcb=pcb, side=side))


_cnt = {}


def _auto(prefix):
    _cnt[prefix] = _cnt.get(prefix, 0) + 1
    return "%s%d" % (prefix, _cnt[prefix])


def r(value, a, b, block, near, side=None):
    P(_auto("R"), "Device:R", value, R, {"1": a, "2": b}, block, ("near", near), side)


def c(value, a, b, block, near, fp=C, side=None):
    P(_auto("C"), "Device:C", value, fp, {"1": a, "2": b}, block, ("near", near), side)


def usbc(ref, value, nets, block, pcb, side):
    n = {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "S1": "GND", "A8": None, "B8": None}
    n.update(nets)
    P(ref, "Connector:USB_C_Receptacle_USB2.0_16P", value, USBC, n, block, pcb, side)


# === 1 Power: USB-C in, LiPo charger with power path, 5 V boost, 3.3 V buck =======================
B = "1 Power: USB-C, LiPo charger, 5V boost, 3V3 buck"
usbc("J1", "USB-C POWER", {"A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS", "A5": "CC1", "B5": "CC2",
                           "A6": None, "B6": None, "A7": None, "B7": None}, B, (30.0, 143.7, 0), "F")
r("5k1", "CC1", "GND", B, "J1")
r("5k1", "CC2", "GND", B, "J1")
P("F1", "Device:Fuse", "PTC 2A", "Fuse:Fuse_1206_3216Metric", {"1": "VBUS", "2": "VIN_USB"}, B, ("near", "J1"), None)
P("U8", "Battery_Management:BQ24075RGT", "BQ24075RGT", "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.68x1.68mm",
  {"13": "VIN_USB", "10": "VSYS", "11": "VSYS", "2": "VBAT", "3": "VBAT", "8": "GND", "17": "GND",
   "1": "CHG_TS", "4": "GND", "5": "VSYS", "6": "GND", "7": "CHG_PG", "9": "CHG_STAT",
   "12": "CHG_ILIM", "14": None, "15": "GND", "16": "CHG_ISET"}, B, (42.0, 140.0, 0), "F")
c("4.7uF", "VIN_USB", "GND", B, "U8", CB)
c("10uF", "VSYS", "GND", B, "U8", CB)
c("4.7uF", "VBAT", "GND", B, "U8", CB)
r("10k", "CHG_TS", "GND", B, "U8")
r("1k1 1%", "CHG_ILIM", "GND", B, "U8")
r("910R 1%", "CHG_ISET", "GND", B, "U8")
P("D4", "Device:LED", "red CHG", "LED_SMD:LED_0603_1608Metric", {"1": "CHG_STAT", "2": "LED_CHG"}, B, ("near", "U8"), None)
r("2k2", "VSYS", "LED_CHG", B, "D4")
P("D5", "Device:LED", "green PWR", "LED_SMD:LED_0603_1608Metric", {"1": "CHG_PG", "2": "LED_PG"}, B, ("near", "U8"), None)
r("2k2", "VSYS", "LED_PG", B, "D5")
# flat single-cell LiPo pack (with protection circuit) behind the lower half of the board, plugged in = swappable
P("BT1", "Device:Battery_Cell", "LiPo 3.7V flat", "Connector_JST:JST_VH_S2P-VH_1x02_P3.96mm_Horizontal",
  {"1": "VBAT", "2": "GND"}, B, (14.0, 88.0, 0), "B")
# Hard power switch on the board (right edge, top): a real toggle in series with ALL loads.
# Off = both 5 V converters and everything behind them are physically disconnected; charging still works.
# The toggle only moves the gate of a P-MOSFET (hard-wired, no software): ON = gate to GND, OFF = gate to source.
# The load current (up to ~4.5 A) flows through Q2, not through the switch contacts.
P("SW9", "Switch:SW_SPDT", "POWER NKK GW12", "Button_Switch_THT:SW_Lever_1P2T_NKK_GW12LxH",
  {"2": "PWR_G", "1": "GND", "3": "VSYS"}, B, ("edge", "right", 16.0, 3.8), "F")
P("Q2", "Transistor_FET:CSD25402Q3A", "CSD25402Q3A", "Package_SON:VSON-8_3.3x3.3mm_P0.65mm_NexFET",
  {"1": "VSW", "2": "VSW", "3": "VSW", "4": "PWR_G", "5": "VSYS"}, B, ("near", "U9"), None)
r("100k", "VSYS", "PWR_G", B, "Q2")
P("U9", "Converter_DCDC:TPS61022", "TPS61022", "Package_DFN_QFN:Texas_RWU0007A_VQFN-7_2x2mm_P0.5mm",
  {"1": "GND", "2": "BOOST_SW", "3": "+5V", "4": "BOOST_FB", "5": "VSW", "6": "GND", "7": "VSW"},
  B, (68.0, 140.5, 0), "F")
P("L3", "Device:L", "1uH 8A", "Inductor_SMD:L_Sunlord_MWSA0503S", {"1": "VSW", "2": "BOOST_SW"}, B, ("near", "U9"), None)
c("22uF", "VSW", "GND", B, "U9", CB)
c("22uF", "+5V", "GND", B, "U9", CB)
c("22uF", "+5V", "GND", B, "U9", CB)
c("22uF", "+5V", "GND", B, "U9", CB)
r("732k 1%", "+5V", "BOOST_FB", B, "U9")
r("100k 1%", "BOOST_FB", "GND", B, "U9")
# second, independent 5 V rail for the USB-A ports: a hungry USB device cannot brown out the Pi
P("U17", "Converter_DCDC:TPS61022", "TPS61022", "Package_DFN_QFN:Texas_RWU0007A_VQFN-7_2x2mm_P0.5mm",
  {"1": "GND", "2": "BOOST2_SW", "3": "+5VU", "4": "BOOST2_FB", "5": "VSW", "6": "GND", "7": "VSW"},
  B, (52.0, 104.0, 0), "F")
P("L4", "Device:L", "1uH 8A", "Inductor_SMD:L_Sunlord_MWSA0503S", {"1": "VSW", "2": "BOOST2_SW"}, B, ("near", "U17"), None)
c("22uF", "VSW", "GND", B, "U17", CB)
c("22uF", "+5VU", "GND", B, "U17", CB)
c("22uF", "+5VU", "GND", B, "U17", CB)
r("732k 1%", "+5VU", "BOOST2_FB", B, "U17")
r("100k 1%", "BOOST2_FB", "GND", B, "U17")
P("U2", "Regulator_Switching:TLV62569DBV", "TLV62569DBV", SOT5,
  {"1": "+5V", "2": "GND", "3": "BUCK_SW", "4": "+5V", "5": "BUCK_FB"}, B, (42.0, 130.0, 0), "F")
P("L1", "Device:L", "2.2uH 3A", "Inductor_SMD:L_Sunlord_MWSA0402S", {"1": "BUCK_SW", "2": "+3V3"}, B, ("near", "U2"), None)
c("10uF", "+5V", "GND", B, "U2", CB)
c("22uF", "+3V3", "GND", B, "U2", CB)
c("22uF", "+3V3", "GND", B, "U2", CB)
r("453k 1%", "+3V3", "BUCK_FB", B, "U2")
r("100k 1%", "BUCK_FB", "GND", B, "U2")
r("200k 1%", "VSW", "BAT_SENSE", B, "U14")
r("100k 1%", "BAT_SENSE", "GND", B, "U14")
c("100nF", "BAT_SENSE", "GND", B, "U14")
for i, n in enumerate(["GND", "VBUS", "+3V3", "+5V", "VSYS", "VBAT", "VIN_USB", "VSW"]):
    PARTS.append(dict(ref="#FLG%d" % (i + 1), sym="power:PWR_FLAG", value="PWR_FLAG", fp="", nets={"1": n},
                      block=B, pcb=None, side="F"))

# === 2 Compute Module ===========================================================================
B = "2 Raspberry Pi Compute Module 4 (Linux, boots from SD, WiFi 2.4/5 GHz + Bluetooth on module)"
P("U10", "multiradio:RaspberryPi_CM4", "CM4 Lite Wireless", "multiradio:RaspberryPi_CM4", dict(CM4_NETS), B,
  (45.0, 62.0, 0), "B")
c("22uF", "+5V", "GND", B, "U10", CB)
c("22uF", "+5V", "GND", B, "U10", CB)
c("100nF", "+5V", "GND", B, "U10")
c("100nF", "CM4_3V3", "GND", B, "U10")
P("D6", "Device:LED", "green ACT", "LED_SMD:LED_0603_1608Metric", {"1": "PI_ACT", "2": "LED_ACT"}, B, (78.0, 88.0, 0), "F")
r("1k", "+3V3", "LED_ACT", B, "D6")

# === 3 SD card ====================================================================================
B = "3 SD card (full size, boot medium)"
P("J7", "Connector:SD_Card", "SD", "Connector_Card:SD_TE_2041021",
  {"1": "SD_D3", "2": "SD_CMD", "3": "GND", "4": "SD_VDD", "5": "SD_CLK", "6": "GND", "7": "SD_D0", "8": "SD_D1",
   "9": "SD_D2", "10": None, "11": None, "12": "GND", "13": None}, B, ("edge", "right", 124.5, 0.5), "F")
P("U11", "Power_Management:AP22804AW5", "AP22804AW5", SOT5,
  {"5": "+3V3", "4": "SD_PWR_ON", "1": "SD_VDD", "2": "GND", "3": None}, B, ("near", "J7"), None)
c("10uF", "SD_VDD", "GND", B, "U11", CB)
c("100nF", "SD_VDD", "GND", B, "J7")
r("100k", "SD_PWR_ON", "+3V3", B, "U11")

# === 4 Gigabit Ethernet ===========================================================================
B = "4 LAN (gigabit PHY is on the Compute Module)"
P("J2", "Connector:RJ45_JK0654219", "JK0654219NL", "Connector_RJ:RJ45_Pulse_JK0654219NL_Horizontal",
  {"11": "ETH0_P", "10": "ETH0_N", "4": "ETH1_P", "5": "ETH1_N", "3": "ETH2_P", "2": "ETH2_N",
   "8": "ETH3_P", "9": "ETH3_N", "12": "ETH_CT1", "6": "ETH_CT2", "1": "ETH_CT3", "7": "ETH_CT4",
   "16": "ETH_LA1", "15": "ETH_LED2", "14": "ETH_LA2", "13": "ETH_LED3", "SH": "GND"}, B, ("edge", "left", 31.5, 2.5), "B")
for i in range(1, 5):
    c("100nF", "ETH_CT%d" % i, "GND", B, "J2")
r("330R", "+3V3", "ETH_LA1", B, "J2")
r("330R", "+3V3", "ETH_LA2", B, "J2")

# === 5 USB: hub, two host ports ====================================================================
B = "5 USB hub + 2x USB-A host"
P("U12", "Interface_USB:USB2514B_Bi", "USB2514B", "Package_DFN_QFN:QFN-36-1EP_6x6mm_P0.5mm_EP3.7x3.7mm",
  {"30": "USB_N", "31": "USB_P", "1": "USBA1_DM", "2": "USBA1_DP", "3": "USBA2_DM", "4": "USBA2_DP",
   "6": "ESP_DM", "7": "ESP_DP", "8": "USB4_DM", "9": "USB4_DP",
   "5": "+3V3", "10": "+3V3", "29": "+3V3", "36": "+3V3", "15": "+3V3", "23": "+3V3", "37": "GND",
   "11": "GND", "14": "HUB_CRFILT", "34": "HUB_PLLFILT", "35": "HUB_RBIAS", "33": "HUB_XI", "32": "HUB_XO",
   "26": "HUB_RST", "27": "+3V3", "12": None, "16": None, "18": None, "20": None,
   "13": "+3V3", "17": "+3V3", "19": "+3V3", "21": "+3V3",
   "22": "HUB_NR1", "28": "HUB_NR0", "24": "HUB_CFG0", "25": "HUB_CFG1"}, B, (33.5, 49.0, 0), "F")
P("Y2", "Device:Crystal_GND24", "24MHz", XTAL, {"1": "HUB_XI", "3": "HUB_XO", "2": "GND", "4": "GND"}, B, ("near", "U12"), None)
c("18pF", "HUB_XI", "GND", B, "Y2")
c("18pF", "HUB_XO", "GND", B, "Y2")
c("1uF", "HUB_CRFILT", "GND", B, "U12")
c("1uF", "HUB_PLLFILT", "GND", B, "U12")
r("12k 1%", "HUB_RBIAS", "GND", B, "U12")
r("10k", "+3V3", "HUB_RST", B, "U12")
c("100nF", "HUB_RST", "GND", B, "U12")
for n in ("HUB_NR1", "HUB_NR0", "HUB_CFG0", "HUB_CFG1"):
    r("10k", n, "GND", B, "U12")
c("4.7uF", "+3V3", "GND", B, "U12", CB)
for i in range(4):
    c("100nF", "+3V3", "GND", B, "U12")
P("J8", "Connector:USB_A_Stacked", "2x USB-A", "Connector_USB:USB_A_CUI_UJ2-ADH-TH_Horizontal_Stacked",
  {"1": "USB_5V", "2": "USBA1_DM", "3": "USBA1_DP", "4": "GND", "5": "USB_5V", "6": "USBA2_DM", "7": "USBA2_DP",
   "8": "GND", "9": "GND"}, B, ("edge", "right", 30.0, 2.5), "B")
P("U13", "Power_Management:AP22804AW5", "AP22804AW5", SOT5,
  {"5": "+5VU", "4": "+5VU", "1": "USB_5V", "2": "GND", "3": None}, B, ("near", "J8"), "F")
c("22uF", "USB_5V", "GND", B, "U13", CB)
c("22uF", "USB_5V", "GND", B, "U13", CB)

# === 6 HID emulator: RP2040 on its own USB-C device port ===========================================
B = "6 USB HID emulator (RP2040: keyboard / mouse on the DEVICE port)"
P("U14", "MCU_RaspberryPi:RP2040", "RP2040", "Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm",
  {"1": "+3V3", "10": "+3V3", "22": "+3V3", "33": "+3V3", "42": "+3V3", "49": "+3V3", "48": "+3V3",
   "43": "+3V3", "44": "+3V3", "45": "+1V1", "23": "+1V1", "50": "+1V1", "57": "GND", "19": "GND",
   "20": "RP_XI", "21": "RP_XO", "24": "RP_SWCLK", "25": "RP_SWDIO", "26": "RP_RUN",
   "46": "RP_DM", "47": "RP_DP", "56": "QSPI_CS", "52": "QSPI_CLK", "53": "QSPI_D0", "55": "QSPI_D1",
   "54": "QSPI_D2", "51": "QSPI_D3", "2": "UART_RP2PI", "3": "UART_PI2RP",
   "36": "HID_VSENSE", "37": "LED_RP", "38": "BAT_SENSE",
   **{str(k): "RP_IO%d" % i for i, k in enumerate([4, 5, 6, 7, 8, 9, 11, 12])},
   "13": "SG_SCK", "14": "SG_MOSI", "15": "SG_MISO", "16": "SG_CS", "17": "SG_DIO0", "18": "SG_DIO2",
   "27": "SG_RST", "28": "BTN_OK", "29": "BTN_BACK", "30": "RP_PIRST",
   **{str(k): None for k in [31, 32] + [34, 35, 39, 40, 41]}},
  B, (51.0, 86.0, 0), "F")
P("U15", "Memory_Flash:W25Q128JVS", "W25Q128JVS", "Package_SO:SOIC-8_5.23x5.23mm_P1.27mm",
  {"1": "QSPI_CS", "2": "QSPI_D1", "3": "QSPI_D2", "4": "GND", "5": "QSPI_D0", "6": "QSPI_CLK", "7": "QSPI_D3",
   "8": "+3V3"}, B, ("near", "U14"), None)
P("Y3", "Device:Crystal_GND24", "12MHz", XTAL, {"1": "RP_XI", "3": "RP_XT", "2": "GND", "4": "GND"}, B, ("near", "U14"), None)
c("15pF", "RP_XI", "GND", B, "Y3")
c("15pF", "RP_XT", "GND", B, "Y3")
r("1k", "RP_XO", "RP_XT", B, "Y3")
c("1uF", "+1V1", "GND", B, "U14")
c("100nF", "+1V1", "GND", B, "U14")
c("100nF", "+1V1", "GND", B, "U14")
c("1uF", "+3V3", "GND", B, "U14")
for i in range(5):
    c("100nF", "+3V3", "GND", B, "U14")
c("100nF", "+3V3", "GND", B, "U15")
r("10k", "+3V3", "QSPI_CS", B, "U15")
r("10k", "+3V3", "RP_RUN", B, "U14")
r("470R", "RP_PIRST", "PI_RUN", B, "U14")
P("SW10", "Switch:SW_Push", "RP BOOTSEL", "Button_Switch_SMD:SW_SPST_B3U-1000P", {"1": "RP_BOOT", "2": "GND"}, B,
  ("near", "U14"), None)
r("1k", "QSPI_CS", "RP_BOOT", B, "SW10")
r("27R", "RP_DM", "HID_DM", B, "U14")
r("27R", "RP_DP", "HID_DP", B, "U14")
P("D7", "Device:LED", "blue HID", "LED_SMD:LED_0603_1608Metric", {"1": "GND", "2": "LED_RPA"}, B, ("near", "U14"), None)
r("1k", "LED_RP", "LED_RPA", B, "D7")
usbc("J9", "USB-C DEVICE (HID)", {"A4": "HID_VBUS", "A9": "HID_VBUS", "B4": "HID_VBUS", "B9": "HID_VBUS",
                                  "A5": "HID_CC1", "B5": "HID_CC2", "A6": "HID_DP", "B6": "HID_DP",
                                  "A7": "HID_DM", "B7": "HID_DM"}, B, (60.0, 143.7, 0), "F")
for _r, _n in (("U20", "USBA1"), ("U21", "USBA2")):
    P(_r, "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
      {"1": _n + "_DM", "6": _n + "_DM", "3": _n + "_DP", "4": _n + "_DP", "2": "GND", "5": "USB_5V"}, "5 USB hub + 2x USB-A host",
      ("near", "J8"), "F")
r("5k1", "HID_CC1", "GND", B, "J9")
r("5k1", "HID_CC2", "GND", B, "J9")
P("U5", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
  {"1": "HID_DM", "6": "HID_DM", "3": "HID_DP", "4": "HID_DP", "2": "GND", "5": "HID_VBUS"}, B, ("near", "J9"), None)
r("10k", "HID_VBUS", "HID_VSENSE", B, "J9")
r("15k", "HID_VSENSE", "GND", B, "J9")

# === 7 Second radio: ESP32-C5 (Wi-Fi 6 dual band, BLE, Zigbee/Thread) ==============================
B = "7 ESP32-C5: WiFi 6 2.4+5 GHz / BLE / Zigbee / Thread (USB to hub)"
P("U1", "multiradio:ESP32-C5-WROOM-1U", "ESP32-C5-WROOM-1U", "multiradio:ESP32-C5-WROOM-1U",
  {"1": "GND", "28": "GND", "29": "GND", "30": "GND", "32": "GND", "2": "+3V3", "3": "ESP_EN",
   "13": "ESP_DM", "14": "ESP_DP", "15": "ESP_BOOT",
   **{k: None for k in "4 5 6 7 8 9 10 11 12 16 17 18 19 21 23 24 25 26 27".split()}}, B, (49.5, 37.0, 0), "F")
c("22uF", "+3V3", "GND", B, "U1", CB)
c("100nF", "+3V3", "GND", B, "U1")
r("10k", "+3V3", "ESP_EN", B, "U1")
c("1uF", "ESP_EN", "GND", B, "U1")
r("10k", "+3V3", "ESP_BOOT", B, "U1")

# === 8 Antennas: detachable SMA on both sides ======================================================
B = "8 Antenna connectors (SMA, screw-on, all on the top edge)"
P("J10", "Connector:Conn_Coaxial", "SMA Pi WiFi/BT", SMA, {"1": "PI_ANT", "2": "GND"}, B, (17.3, 2.1, 180), "F")
P("J11", "Connector:Conn_Coaxial", "U.FL to CM4", UFL, {"1": "PI_ANT", "2": "GND"}, B, (15.0, 9.5, 270), "F")
P("J12", "Connector:Conn_Coaxial", "SMA ESP WiFi6", SMA, {"1": "ESP_ANT", "2": "GND"}, B, (82.0, 2.1, 180), "F")
P("J13", "Connector:Conn_Coaxial", "U.FL to ESP32", UFL, {"1": "ESP_ANT", "2": "GND"}, B, (82.0, 9.5, 270), "F")
P("J3", "Connector:Conn_Coaxial", "SMA LoRa 868", SMA, {"1": "LORA_ANT", "2": "GND"}, B, (54.0, 2.1, 180), "F")
P("J4", "Connector:Conn_Coaxial", "SMA GNSS", SMA, {"1": "GNSS_RF", "2": "GND"}, B, (8.5, 2.1, 180), "F")
P("J16", "Connector:Conn_Coaxial", "SMA Sub-GHz 433", SMA, {"1": "SG_ANT", "2": "GND"}, B, (35.3, 2.1, 180), "F")
P("J17", "Connector:Conn_Coaxial", "SMA LoRa 433", SMA, {"1": "LORA2_ANT", "2": "GND"}, B, (73.0, 2.1, 180), "F")

# === 9 LoRa ========================================================================================
B = "9 LoRa 868 MHz (SX1262 module on SPI1)"
P("U4", "multiradio:Ra-01SH", "Ra-01SH", "RF_Module:Ai-Thinker-Ra-01-LoRa",
  {"1": "LORA_ANT", "2": "GND", "9": "GND", "16": "GND", "3": "+3V3", "4": "LORA_RST",
   "10": "LORA_BUSY", "6": "LORA_DIO1", "5": None, "7": None, "8": None, "11": None,
   "12": "L_SCK", "13": "L_MISO", "14": "L_MOSI", "15": "LORA_CS"}, B, (47.0, 14.5, 270), "F")
c("10uF", "+3V3", "GND", B, "U4", CB)
c("100nF", "+3V3", "GND", B, "U4")
r("10k", "+3V3", "LORA_CS", B, "U4")

# === 16 Second LoRa, 433 MHz (SX1278 module, shares SPI1 and reset with the 868 MHz module) ===========
B = "16 LoRa 433 MHz (SX1278 module on SPI1)"
P("U18", "RF_Module:Ai-Thinker-Ra-01", "Ra-01 433MHz", "RF_Module:Ai-Thinker-Ra-01-LoRa",
  {"1": "LORA2_ANT", "2": "GND", "9": "GND", "16": "GND", "3": "+3V3", "4": "LORA_RST", "5": "LORA2_DIO0",
   "6": None, "7": None, "8": None, "10": None, "11": None,
   "12": "L_SCK", "13": "L_MISO", "14": "L_MOSI", "15": "LORA2_CS"}, B, (66.0, 14.5, 270), "F")
c("10uF", "+3V3", "GND", B, "U18", CB)
c("100nF", "+3V3", "GND", B, "U18")
r("10k", "+3V3", "LORA2_CS", B, "U18")

# === 17 Sub-GHz FSK/OOK transceiver on the RP2040 (exact timing for raw capture / replay) =============
B = "17 Sub-GHz 433 MHz FSK/OOK (RFM69HCW on the RP2040)"
P("U19", "RF_Module:RFM69HCW", "RFM69HCW-433", "RF_Module:HOPERF_RFM9XW_SMD",
  {"1": "GND", "8": "GND", "10": "GND", "13": "+3V3", "9": "SG_ANT", "2": "SG_MISO", "3": "SG_MOSI",
   "4": "SG_SCK", "5": "SG_CS", "6": "SG_RST", "14": "SG_DIO0", "16": "SG_DIO2",
   "7": None, "11": None, "12": None, "15": None}, B, (28.3, 14.5, 90), "F")
c("10uF", "+3V3", "GND", B, "U19", CB)
c("100nF", "+3V3", "GND", B, "U19")
r("10k", "+3V3", "SG_CS", B, "U19")
r("10k", "SG_RST", "GND", B, "U19")

# === 18 NFC / RFID 13.56 MHz: connector for a PN532 module (its coil must sit behind the case wall) ===
B = "18 NFC/RFID connector (PN532 module, I2C)"
P("J18", "Connector_Generic:Conn_01x06", "NFC PN532", "Connector_JST:JST_SH_SM06B-SRSS-TB_1x06-1MP_P1.00mm_Horizontal",
  {"1": "GND", "2": "+3V3", "3": "SDA", "4": "SCL", "5": "NFC_IRQ", "6": "NFC_RST"}, B, ("near", "J5"), "F")

# === 19 Internal USB port (hub port 4) for an SDR receiver stick ====================================
B = "19 Internal USB for an SDR receiver stick (RTL-SDR, 24-1700 MHz receive)"
P("J19", "Connector_Generic:Conn_01x04", "USB SDR", "Connector_JST:JST_PH_B4B-PH-K_1x04_P2.00mm_Vertical",
  {"1": "+5VU", "2": "USB4_DM", "3": "USB4_DP", "4": "GND"}, B, (14.0, 60.0, 0), "F")
P("U22", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
  {"1": "USB4_DM", "6": "USB4_DM", "3": "USB4_DP", "4": "USB4_DP", "2": "GND", "5": "+5VU"}, B, ("near", "J19"), "F")

# === 10 GNSS =======================================================================================
B = "10 GNSS (u-blox MAX-M10S on I2C)"
P("U6", "RF_GPS:MAX-M10S", "MAX-M10S", "RF_GPS:ublox_MAX",
  {"1": "GND", "10": "GND", "12": "GND", "2": None, "3": None, "4": "GNSS_PPS", "5": None,
   "6": None, "7": "+3V3", "8": "+3V3", "9": None, "11": "GNSS_RF", "13": None, "14": "VCC_RF",
   "15": None, "16": "SDA", "17": "SCL", "18": None}, B, (5.2, 13.5, 90), "F")
P("L2", "Device:L", "27nH", "Inductor_SMD:L_0402_1005Metric", {"1": "GNSS_BIAS", "2": "GNSS_RF"}, B, ("near", "U6"), None)
r("10R", "VCC_RF", "GNSS_BIAS", B, "L2")
c("10nF", "GNSS_BIAS", "GND", B, "L2")
c("100nF", "+3V3", "GND", B, "U6")
c("10uF", "+3V3", "GND", B, "U6", CB)

# === 11 Infrared ===================================================================================
B = "11 Infrared TX / RX"
P("D3", "Device:LED", "IR 940nm", "LED_THT:LED_D3.0mm_Horizontal_O1.27mm_Z2.0mm_IRGrey",
  {"1": "IR_K", "2": "IR_A"}, B, ("edge", "top", 47.6, 3.0), "B")
r("33R", "+5V", "IR_A", B, "D3", side="F")
P("Q1", "Transistor_FET:AO3400A", "AO3400A", SOT3, {"1": "IR_G", "2": "GND", "3": "IR_K"}, B, ("near", "D3"), "F")
r("100R", "IR_TX", "IR_G", B, "Q1")
r("100k", "IR_G", "GND", B, "Q1")
P("U7", "Interface_Optical:TSOP382xx", "TSOP38238", "OptoDevice:Vishay_MINICAST-3Pin",
  {"1": "IR_RX", "2": "GND", "3": "+3V3"}, B, ("edge", "top", 66.5, 1.0), "B")
c("100nF", "+3V3", "GND", B, "U7", side="F")

# === 12 Display ====================================================================================
B = "12 Display: 3.7in e-paper 480x280 (black/white), 8-pin SPI cable to the panel driver board"
P("J6", "Connector_Generic:Conn_01x08", "E-PAPER SPI", "Connector_JST:JST_SH_SM08B-SRSS-TB_1x08-1MP_P1.00mm_Horizontal",
  {"1": "+3V3", "2": "GND", "3": "MOSI", "4": "SCK", "5": "EPD_CS", "6": "EPD_DC", "7": "EPD_RST", "8": "EPD_BUSY"},
  B, (45.0, 99.0, 0), "F")
c("10uF", "+3V3", "GND", B, "J6", CB)
c("100nF", "+3V3", "GND", B, "J6")

# === 13 Buttons ====================================================================================
B = "13 Buttons (I2C expander, interrupt to the Pi)"
P("U16", "Interface_Expansion:PCF8574", "PCF8574", "Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm",
  {"1": "GND", "2": "GND", "3": "GND", "8": "GND", "16": "+3V3", "14": "SCL", "15": "SDA", "13": "BTN_INT",
   "4": "BTN_UP", "5": "BTN_DOWN", "6": "BTN_LEFT", "7": "BTN_RIGHT", "9": "BTN_OK", "10": "BTN_BACK",
   "11": "NFC_IRQ", "12": "NFC_RST"}, B, (10.0, 133.0, 0), "F")
c("100nF", "+3V3", "GND", B, "U16")
r("10k", "+3V3", "BTN_INT", B, "U16")
# layout from the user's sketch: ring of four direction buttons on the left, OK right of it, BACK upper right
for ref, name, net, xy in [("SW1", "UP", "BTN_UP", (27.0, 99.5)), ("SW2", "DOWN", "BTN_DOWN", (27.0, 120.5)),
                           ("SW3", "LEFT", "BTN_LEFT", (17.0, 110.0)), ("SW4", "RIGHT", "BTN_RIGHT", (37.0, 110.0)),
                           ("SW5", "OK", "BTN_OK", (58.0, 121.5)), ("SW6", "BACK", "BTN_BACK", (76.5, 102.0))]:
    P(ref, "Switch:SW_Push", name, BTN, {"1": net, "2": "GND"}, B, (xy[0], xy[1], 0), "F")

# === 15 Tool port: 8 protected RP2040 I/Os for reading and writing other hardware ===================
B = "15 Tool port (RP2040 GPIO2-9): UART / I2C / SPI / 1-Wire / SWD / JTAG, flash chips, logic analyzer"
P("J14", "Connector_Generic:Conn_02x06_Odd_Even", "TOOL PORT", "Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical",
  {"1": "+3V3", "2": "+5V", "3": "GND", "4": "GND", **{str(5 + i): "TOOL_IO%d" % i for i in range(8)}},
  B, (86.5, 46.0, 0), "F")
for _i in range(8):
    r("100R", "RP_IO%d" % _i, "TOOL_IO%d" % _i, B, "J14")
for _k, _r in enumerate(("U23", "U24")):
    P(_r, "Power_Protection:SRV05-4", "SRV05-4", "Package_TO_SOT_SMD:SOT-23-6",
      {"2": "GND", "5": "+3V3", **{pin: "TOOL_IO%d" % (4 * _k + j) for j, pin in enumerate("1346")}}, B, ("near", "J14"), "F")

# === 14 Expansion / mechanics ======================================================================
B = "14 Expansion and mounting"
P("J5", "Connector_Generic:Conn_01x04", "Qwiic I2C", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
  {"1": "GND", "2": "+3V3", "3": "SDA", "4": "SCL"}, B, (84.0, 74.0, 90), "F")
for i, (x, y) in enumerate([(1, 4), (89, 4), (1, 144), (89, 144), (1, 89), (89, 89)]):
    P("H%d" % (i + 1), "Mechanical:MountingHole", "M2.5", "MountingHole:MountingHole_2.7mm_M2.5", {}, B, (x, y, 0))

POWER_NETS = ["+5V", "VBUS", "VIN_USB", "VSYS", "VBAT", "+3V3", "BOOST_SW", "BUCK_SW", "USB_5V", "SD_VDD",
              "IR_A", "IR_K", "HID_VBUS", "CM4_3V3", "+1V1", "+5VU", "BOOST2_SW", "VSW"]

RF_NETS = ["LORA_ANT", "GNSS_RF", "PI_ANT", "ESP_ANT", "LORA2_ANT", "SG_ANT"]
