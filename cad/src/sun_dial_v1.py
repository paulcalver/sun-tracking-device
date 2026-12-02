#!/usr/bin/env python3
"""CAD assembly: sun dial v1 (CadQuery). Draft, nothing built or tested.

Builds on cad/src/sun_dial_small.py (same frame, motors, base and turntable, printed two-colour discs). v1 has no inner glow: the only
light is the peak indicator.
  - 10 pinholes (1.5 mm) per face, every 6 degrees from 12 to 66 (London's daily peak runs about 15 to 62), +X side, upper half
  - one SK6812-E reverse-mount LED per hole (Adafruit 4960), held in a printed carrier that registers in a shallow recess in the face
    plate. The LED body drops into a pocket facing the hole and its leads rest on the back of the carrier, where the wires are soldered
  - wiring features from the glow variant's wiring pass: spool flanges, cable-tie slots at both ends of the rotating cable
  - base boards sized for the Adafruit HUSB238 PD breakout and MPM3610 5 V buck, with a larger USB-C opening
The glow variant (sun_dial_glow.py) is unchanged and kept for later.

Usage (from the repo root):
  python3 cad/src/sun_dial_v1.py [--az DEG] [--el DEG] [--up y|z] [--check]
Writes cad/out/sun-dial/sun-dial-v1/, bom/sun-dials/bom-sun-dial-v1.csv and previews in cad/media/previews/sun-dial-v1/.
"""
import argparse
import csv
import math

import cadquery as cq

import sun_dial_small as sd

CAD = sd.CAD
OUTD = CAD / "out" / "sun-dial" / "sun-dial-v1"
IMG = CAD / "media" / "previews" / "sun-dial-v1"
BOMF = CAD.parent / "bom" / "sun-dials" / "bom-sun-dial-v1.csv"
INT, FT = sd.INT, sd.FT

# ---- peak indicator (mm, frame-local: axis +Z, up +Y, the sun side is +X)
PEAK_ANGLES = tuple(range(12, 67, 6))          # 10 holes
PEAK_R = sd.WIN_R + 3.5                        # 54.5
HOLE_R = 0.75
LED_L, LED_W, LED_H = 3.1, 2.7, 1.7            # SK6812-E body (supplier listing); L is radial, leads in and out
LEAD_SPAN = 5.6                                # ASSUMED tip to tip, not on the listing: measure before printing
CAR_HW = 2.8                                   # carrier half width: band r 51.7 to 57.3
CAR_REC, CAR_T = 0.8, 3.0                      # sits 0.8 into the face plate, 3 mm thick
CAR_A0, CAR_A1 = 9, 69
LED_C, LEAD_C, CAR_C = "#f1c40f", "#b89b3c", "#2b2b2b"

# ---- cable (as in the glow variant's wiring pass)
FLANGE_R = 30.0
TIE_X = ((-34.1, -32.5), (-27.5, -25.9))
TIE_Z = (-10.1, -6.9)
BASE_TIE_X = ((-4.2, -2.6), (2.6, 4.2))
BASE_TIE_Y = (-29.0, -25.8)


def peak_pts():
    return [(a, PEAK_R * math.cos(math.radians(a)), PEAK_R * math.sin(math.radians(a))) for a in PEAK_ANGLES]


def arc_band(r0, r1, z0, z1, a0=CAR_A0, a1=CAR_A1, step=3):
    ang = [math.radians(a) for a in range(a0, a1 + 1, step)]
    outer = [(r1 * math.cos(a), r1 * math.sin(a)) for a in ang]
    inner = [(r0 * math.cos(a), r0 * math.sin(a)) for a in reversed(ang)]
    return cq.Workplane("XY").workplane(offset=z0).polyline(outer + inner).close().extrude(z1 - z0)


def depth(sgn):
    """d is measured inward from the inner face of the face plate (negative = into the plate); returns the local z range."""
    zb = INT if sgn > 0 else -INT

    def zi(d0, d1):
        a, b = zb - sgn * d0, zb - sgn * d1
        return min(a, b), max(a, b)

    return zi


# ---- frame pieces (the base script calls these by name, so patch them in)
_tub, _lid = sd.frame_tub, sd.frame_lid


def peak_cuts(plate, sgn):
    zi = depth(sgn)
    plate = plate.cut(arc_band(PEAK_R - CAR_HW - 0.15, PEAK_R + CAR_HW + 0.15, *zi(-CAR_REC, 0.2), a0=CAR_A0 - 1, a1=CAR_A1 + 1, step=1))
    for _, x, y in peak_pts():
        plate = plate.cut(sd.cylz(HOLE_R, *zi(-FT - 1, 0.5), x, y))
    return plate


def tub_v1():
    t = _tub()
    for x0, x1 in TIE_X:                                                       # cable-tie slots through the floor
        t = t.cut(sd.box(x0, x1, -sd.S / 2 - 1, -sd.S / 2 + FT + 1, *TIE_Z))
    t = t.cut(sd.box(TIE_X[0][0], TIE_X[1][1], -sd.S / 2 - 0.1, -sd.S / 2 + 1.5, *TIE_Z))   # strap groove on the underside
    return peak_cuts(t, 1)


def lid_v1():
    return peak_cuts(_lid(), -1)


sd.frame_tub, sd.frame_lid = tub_v1, lid_v1


def peak_parts(sgn):
    """Carrier, LED bodies and leads for one face (sgn +1 front, -1 back)."""
    zi = depth(sgn)
    car = arc_band(PEAK_R - CAR_HW, PEAK_R + CAR_HW, *zi(-CAR_REC, CAR_T - CAR_REC))
    back = CAR_T - CAR_REC                                                     # d of the carrier's back face
    bodies, leads = [], []
    for a, x, y in peak_pts():
        def place(wp):
            return sd._shape(wp.rotate((0, 0, 0), (0, 0, 1), a).translate((x, y, 0)))
        pl, pw = LED_L + 0.3, LED_W + 0.3
        car = car.cut(sd.box(-pl / 2, pl / 2, -pw / 2, pw / 2, *zi(back - LED_H - 0.2, back + 0.1)).rotate((0, 0, 0), (0, 0, 1), a).translate((x, y, 0)))
        car = car.cut(sd.cylz(0.9, *zi(-CAR_REC - 0.5, back - LED_H), x, y))   # light well to the pinhole
        bodies.append(place(sd.box(-LED_L / 2, LED_L / 2, -LED_W / 2, LED_W / 2, *zi(back - LED_H, back))))
        for s in (1, -1):
            x0, x1 = sorted((s * LED_L / 2, s * LEAD_SPAN / 2))
            leads.append(place(sd.box(x0, x1, -1.1, 1.1, *zi(back, back + 0.2))))
    return car, cq.Compound.makeCompound(bodies), cq.Compound.makeCompound(leads)


def rework_base_and_tray():
    """Cable spool flanges and tie slots, frame tie slots on the tray, USB-C opening big enough for a plug."""
    for i, (nm, sh, c, g) in enumerate(sd.PARTS_L):
        if nm == "base_shell":
            f = sd.BASE_FLOOR
            lo = sd.cylz(FLANGE_R, f - 0.5, f + 2.0).cut(sd.cylz(sd.SPOOL_RI, f - 1, f + 3))
            hi = sd.cylz(24.0, 28.0, sd.SPOOL_Z1).cut(sd.cylz(sd.SPOOL_RI, 27.0, sd.SPOOL_Z1 + 1))
            sh = sh.fuse(sd._shape(lo)).fuse(sd._shape(hi))
            sh = sh.cut(sd._shape(sd.box(sd.SPOOL_RO - 3, FLANGE_R + 1, -3, 3, f - 1, f + 6)))          # motor leads
            for x0, x1 in BASE_TIE_X:
                sh = sh.cut(sd._shape(sd.box(x0, x1, *BASE_TIE_Y, -1.0, f + 3.0)))
            sh = sh.cut(sd._shape(sd.box(BASE_TIE_X[0][0], BASE_TIE_X[1][1], *BASE_TIE_Y, -0.1, 1.5)))   # strap groove underneath
            sh = sh.cut(sd._shape(sd.box(-6.5, 6.5, -sd.BASE_R - 1, -sd.BASE_R + sd.BASE_WALL + 1.5, 8.5, 15.5)))   # USB-C plug, 13 x 7
            sd.PARTS_L[i] = (nm, sh, c, g)
        if nm == "arm_tray":
            for x0, x1 in TIE_X:
                sh = sh.cut(sd._shape(sd.box(x0, x1, -sd.S / 2 + FT - 1, -sd.S / 2 + FT + 3, *TIE_Z)))
            sd.PARTS_L[i] = (nm, sh, c, g)


def build():
    sd.PRINT = sd.PRINT + ("peak_carrier",)
    sd.PRINT_ROT.update({"peak_carrier_front": 90, "peak_carrier_back": -90})      # flat, LED pockets facing up
    sd.PRINT_DISCS = True
    sd.build()
    W = sd.W
    for sgn, nm in ((1, "front"), (-1, "back")):
        car, bodies, leads = peak_parts(sgn)
        sd.add(f"peak_carrier_{nm}", W(car), CAR_C, "yaw")
        sd.add(f"led_peak_leds_{nm}", W(bodies), LED_C, "yaw")
        sd.add(f"led_peak_leads_{nm}", W(leads), LEAD_C, "yaw")
    rework_base_and_tray()

    # base boards with real sizes (replace the placeholders)
    sd.PARTS_L[:] = [p for p in sd.PARTS_L if p[0] not in ("pd_usbc_keepout", "buck_keepout")]
    z0 = sd.BASE_FLOOR + 3.0
    sd.add("pd_husb238_keepout", sd.box(-10.1, 10.1, -66.0, -41.5, z0, z0 + 4.9), sd.KEEP_C)          # 24.5 x 20.2 x 4.9
    sd.add("buck_mpm3610_base_keepout", sd.box(21.5, 38.5, -50.0, -40.0, z0, z0 + 3.3), sd.KEEP_C)    # 17 x 10 x 3.3
    sd.add("base_cable_plug_keepout", sd.box(-6, 6, -38.5, -31.5, z0, z0 + 7.0), sd.KEEP_C)           # JST-PH 4 pin

    # frame boards
    yf = -(sd.S / 2 - FT)
    sd.add("frame_hub_keepout", W(sd.box(-24, -5.5, yf + 2.0, yf + 11.0, -17.5, -6.5)), sd.KEEP_C, "yaw")     # cable plug, level shifter, capacitor
    sd.add("buck_mpm3610_frame_keepout", W(sd.box(6, 23, yf + 2.0, yf + 5.3, -17.0, -7.0)), sd.KEEP_C, "yaw")
    sd.add("lid_plug_keepout", W(sd.box(-5, 5, 48.5, 53.0, -14.0, -6.0)), sd.KEEP_C, "yaw")                  # JST-PH 3 pin


def write_bom():
    rows = [
        ("print", f"White PETG or ASA: {sd.DISC_D:.0f} mm discs with a {sd.PD} mm black inlay line (front disc; back disc with hub 2 in one piece)", 2, "print_ready/disc_*_2colour.step, 2 colours via the AMS"),
        ("print", "PETG-CF black: frame tub, frame lid (10 pinholes and a carrier recess each), arm and tray", 3, "Bambu P1S, hardened nozzle"),
        ("print", "PETG-CF black: peak LED carrier, one per face", 2, "check the LED fit on a test piece first"),
        ("print", "PETG-CF: turntable, base shell with cable spool, az adapter, elevation adapter", 4, ""),
        ("buy", "iPower GM2804 gimbal motor with AS5048A encoder", 2, "elevation and azimuth; confirm torque and screw size"),
        ("buy", "SimpleFOC Mini driver", 2, "one in the base, one in the frame"),
        ("buy", "XIAO ESP32-S3 (base, owned) and XIAO RP2040 (frame)", 2, ""),
        ("buy", "Adafruit 4960 NeoPixel reverse-mount SK6812-E, 10 pack", 3, "10 per face plus spares"),
        ("buy", "Adafruit 5807 USB-C PD dummy breakout (HUSB238), jumpers set to 12 V; USB-C supply that offers 12 V", 1, "cut the 5 V jumper, close 12 V; measure before connecting"),
        ("buy", "Adafruit 4739 MPM3610 5 V buck breakout", 2, "one in the base, one in the frame"),
        ("buy", "74AHCT125 level shifter, 330 ohm resistor, 100 uF capacitor, perfboard about 18 x 11 mm", 1, "LED data 3.3 V to 5 V, frame"),
        ("buy", "RTC breakout (DS3231 type); compass optional, may be disturbed by the motors", 1, "sizes are placeholders"),
        ("buy", "Silicone cable, 4 cores 24 to 26 AWG: 12 V, ground, serial, spare; about 300 mm", 1, "check the cores fit PH crimps"),
        ("buy", "JST-PH plugs and sockets: 4-pin (cable, both ends), 3-pin (lid LEDs); thin hook-up wire", 3, "owned; check wire order"),
        ("buy", "Cable ties 2.5 mm wide", 6, "strain relief at the frame floor and the spool"),
        ("buy", "Steel rod 3 mm, 35 mm long (posts) and steel pin 6 mm, 20 mm long", 3, "cut from bars"),
        ("buy", "M3 heat-set inserts x12, M3 and M2 screws, grub screws, thread-lock, glue", 1, "fasteners not modelled"),
    ]
    BOMF.parent.mkdir(exist_ok=True)
    with open(BOMF, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["process", "item", "qty", "note"])
        w.writerows(rows)
    print("Wrote", BOMF)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--az", type=float, default=90.0)
    ap.add_argument("--el", type=float, default=0.0)
    ap.add_argument("--up", choices=("y", "z"), default="y")
    ap.add_argument("--check", action="store_true", help="run interference checks, no export")
    a = ap.parse_args()
    sd.OUTD, sd.PARTS, sd.IMG, sd.BOMF = OUTD, OUTD / "parts", IMG, BOMF
    build()
    print(f"Peak indicator: {len(PEAK_ANGLES)} pinholes per face at {PEAK_ANGLES[0]} to {PEAK_ANGLES[-1]} deg, r {PEAK_R:.1f}")

    if a.check:
        movers = {n for n, _, _, g in sd.PARTS_L if g == "el"}
        total = 0
        for el, az in ((0, 90), (60, 135), (-90, 200), (90, 20)):
            bad = sd.clashes(sd.posed(az, el), only_with=movers)
            total += len(bad)
            if bad:
                print(f"az {az} el {el}: {len(bad)} clashes", bad[:8])
        print("total clashes in the moving checks:", total)
        static = sd.clashes(sd.posed(90, 0))
        print("static clashes:", len(static), static[:12])
        return

    OUTD.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    sd.export_parts(a.up == "y")
    write_bom()
    sd.assemble(a.az, a.el, a.up == "y").save(str(OUTD / "sun-dial-v1-assembly.step"))
    print("Wrote", OUTD / "sun-dial-v1-assembly.step")
    P = sd.posed(a.az, a.el)
    sd.render(P, IMG / "overview.png", [(14, -58, "Sun dial v1, 3/4 view"), (4, -90, "Front")])
    sd.render(P, IMG / "section.png", [(0, 0, "Section through the axis, x > 0 removed")], cut=(0, 400, -400, 400, -10, 400), zoom=1.4)
    sd.render(P, IMG / "peak-inside.png", [(0, -90, "Front face removed: peak LED carrier on the back face")],
              hide=("disc_", "strip_", "frame_tub", "peak_carrier_front", "led_peak_leds_front", "led_peak_leads_front", "post_", "adapter_hub", "hub2"),
              box_=(-75, 75, -75, 75, sd.ZC - 70, sd.ZC + 70), zoom=1.5)
    print("Wrote previews to", IMG)


if __name__ == "__main__":
    main()
