# Sun dial v1: build and wiring

Draft, nothing built or tested. CAD: `cad/src/sun_dial_v1.py` (check with `--check`, 0 clashes).
Files: `cad/out/sun-dial/sun-dial-v1/`, BOM: `bom/sun-dials/bom-sun-dial-v1.csv`.
The glow version (`sun_dial_glow.py`, `docs/sun-dials/sun-dial-glow.md`) is kept for later; its wiring notes are in commit d34328a.

## What v1 is

The smallest dial (100 mm printed discs, 120 mm frame, 140 mm base) with no inner glow. The only light is the peak indicator:
10 pinholes per face at 12 to 66 degrees, one SK6812-E LED behind each.

## Peak LED carrier

- Registers 0.8 mm into a recess in the face plate; glue it in. Print flat, pockets up.
- Each LED drops in from the back, lens toward the pinhole, leads resting on the carrier's back face.
- Leads point inwards and outwards. Pin numbers from the OPSCO SK6812MINI-E datasheet are 1 VDD, 2 DOUT, 3 GND, 4 DIN; check them against the parts you receive, as revisions differ.
- Wiring per face: a bare 5 V arc, a bare ground arc, and a short link from each DOUT to the next DIN.
- **Measure before printing:** the 5.6 mm lead span is an assumption, and how far the lens stands from the leads is unknown. Print one carrier and try an LED.

## Power

| Rail | Source | Goes to |
|---|---|---|
| 12 V | Adafruit HUSB238 PD breakout set to 12 V | both motor drivers, both 5 V bucks |
| 5 V base | MPM3610 buck | XIAO ESP32-S3, sensors |
| 5 V frame | MPM3610 buck on the frame tray | XIAO RP2040 (5 V pin), level shifter, peak LEDs |

Only 12 V, ground and serial cross the rotation. The LEDs are tiny loads: about 12 mA per colour channel, with one lit per face.
Set the PD breakout by cutting the 5 V jumper and closing 12 V, and measure the output before connecting anything.

## Cable

4 cores, about 300 mm: 12 V, ground, serial (base TX to frame RX), spare.

- Tied at the spool flange in the base, one layer round the spool, up through the turntable and frame floor, tied to the tray.
- Travel about +/-150 degrees, held in firmware using the azimuth encoder. There is no mechanical stop.
- JST-PH 4-pin both ends. Check that the cable cores fit the PH crimps, and the colour order of ready-made leads.

## Pin maps

XIAO ESP32-S3, base:

| Pin | Function |
|---|---|
| D0, D1, D2 | azimuth driver PWM A, B, C |
| D3 | azimuth driver enable |
| D4, D5 | I2C SDA, SCL: RTC (and compass if fitted) |
| D6 | UART TX to frame |
| D7 | azimuth encoder CS |
| D8, D9, D10 | encoder SPI SCK, MISO, MOSI |

XIAO RP2040, frame:

| Pin | Function |
|---|---|
| D0, D1, D2 | elevation driver PWM A, B, C |
| D3 | elevation driver enable |
| D4 | elevation encoder CS |
| D5 | spare |
| D6 | LED data, through the 74AHCT125 |
| D7 | UART RX from base |
| D8, D9, D10 | encoder SPI SCK, MISO, MOSI |

## LED chain

RP2040 D6, level shifter, 330 ohm, front arc (12 to 66 degrees, index 0 to 9), 3-pin lid plug, back arc (66 down to 12, index 10 to 19).
A 100 uF capacitor across the LED 5 V.

## Not done

- Firmware: none for the sun dial yet.
- Setup routine for north, disc level and the clock.
- Board keep-outs: PD breakout 24.5 x 20.2 x 4.9 mm (supplier figure); buck 17 x 10 mm (figure for the 3.3 V sibling board); the rest are placeholders.
  The way round the PD breakout sits, and its USB-C socket height, need checking against the 13 x 7 mm opening.
- The compass keep-out is still in the base; whether to fit it is open.

## Test order

1. One motor, driver and encoder on the bench.
2. Elevation motor holding and turning both discs; check warmth.
3. An LED behind a 1.5 mm pinhole in daylight.
4. LED fit in a printed carrier.
5. Cable winding back and forth on a printed spool, before relying on the base print.
