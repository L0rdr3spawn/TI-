# MR-1 Handheld Funk-Board

Platine im Game-Boy-Format (90 × 148 mm): Raspberry Pi Compute Module 4 als Linux-Rechner, 3,5-Zoll-Touchbildschirm,
acht Tasten, LiPo-Akku, zwei USB-A-Buchsen, SD-Karte, Gigabit-LAN und mehrere Funkteile mit abschraubbaren
SMA-Antennen an der Oberkante. LAN sitzt links, USB-A rechts.

**Stand: Entwurf 0.2.** Schaltplan fertig, Bauteile platziert, Leiterbahnen noch nicht verlegt. Nicht fertigungsreif.

## Funktionen

| Funktion | Bauteil |
|---|---|
| Linux, Boot von SD, WLAN 2,4/5 GHz, Bluetooth, LAN | Raspberry Pi CM4 (Lite, Wireless) |
| WLAN 6 Dual-Band, BLE, Zigbee, Thread | ESP32-C5-WROOM-1U (per USB am Hub) |
| Maus/Tastatur simulieren (USB-C DEVICE), Akkuspannung messen | RP2040 + W25Q128 |
| 2 × USB-A Host | USB2514B Hub + AP22804 |
| LoRa 868 MHz | Ai-Thinker Ra-01SH (SX1262) an SPI1 |
| GNSS | u-blox MAX-M10S an I2C |
| Infrarot senden/empfangen | IR-LED + AO3400A, TSOP38238 |
| Akku, Laden, 5 V, 3,3 V | BQ24075, TPS61022, TLV62569 |
| Tasten | PCF8574 (I2C, Interrupt an GPIO27) |
| Bildschirm | 14-polige Buchse für 3,5" SPI-TFT (MSP3520-Typ) an SPI0 |

Die Belegung der Pi-GPIOs steht in `tools/design.py` (`GPIO`).

## Dateien

- `hardware/mr1.kicad_sch`, `hardware/mr1.kicad_pcb`, `hardware/mr1.kicad_pro`: KiCad-7-Projekt
- `hardware/out/`: Schaltplan als PDF, Platine als SVG (Vorder- und Rückseite)
- `hardware/lib/multiradio.pretty`: Footprints für CM4 und ESP32-C5
- `tools/`: Generator. `design.py` ist die einzige Quelle für Schaltplan und Platine.
- `preview/index.html`: interaktive Vorschau

Neu erzeugen:

```
python3 tools/gen_sch.py
/usr/bin/python3 tools/gen_pcb.py place     # braucht KiCad 7 (pcbnew)
```

`gen_pcb.py place` schreibt zusätzlich `build/mr1.dsn` für den Autorouter Freerouting;
`gen_pcb.py finish build/mr1.ses` liest das Ergebnis ein, füllt die Masseflächen und schreibt einen DRC-Bericht.
Dieser Schritt ist noch nicht gelaufen.

## Vor der Fertigung zu prüfen

- Leiterbahnen verlegen. LAN-Paare, USB und die Antennenleitungen (50 Ω) von Hand, nicht per Autorouter.
- Alle Pinbelegungen gegen die Hersteller-Datenblätter prüfen. Die Hersteller-Seiten waren beim Entwurf nicht
  erreichbar; Quellen waren KiCad-Bibliotheken, die Espressif-KiCad-Bibliothek, `jkiv/cm4-carriers` (CM4) und
  Suchergebnisse. Besonders: CM4-Stecker, Ra-01SH, BQ24075 (ILIM/ISET-Widerstände, TMR), TPS61022
  (Feedback-Teiler), USB2514B (Strap-Pins), Mittelanzapfungen der LAN-Buchse, GNSS-Antennenspeisung.
- Das Bildschirm-Modul festlegen und Befestigungslöcher ergänzen.
- Akku nur mit Schutzschaltung verwenden; Polung des JST-Steckers prüfen.
- Sendeleistung und Frequenzen nach den örtlichen Funkregeln einstellen.

## Lizenzhinweise

Der CM4-Footprint und die Pin-Tabelle stammen aus `jkiv/cm4-carriers` (BSD 2-Clause, © 2021 Jon Kivinen).
Der ESP32-C5-Footprint stammt aus `espressif/kicad-libraries` (CC-BY-SA 4.0 mit KiCad-Ausnahme).
