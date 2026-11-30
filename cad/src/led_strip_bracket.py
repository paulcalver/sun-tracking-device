#!/usr/bin/env python3
"""Bracket for a continuous LED strip bar in front of the 100 mm six-mirror wall piece (CadQuery). Draft: the aluminium LED channel has not been
ordered, so its cross-section is a set of named constants (marked MEASURE) at the top.

One 24 V warm-white COB strip (820 mm, X = -60 to 760) sits in a black aluminium surface-mount LED channel (17 x 8 mm, with an opal
diffuser cover) that is held out in front of the mirrors by identical printed ASA-CF brackets, one under each spindle by default (BRACKET_X, 4 to 6 work).
Each bracket reuses the spot holder's clamp: a back plate on an M5 slide-in T-nut and an M5 x 8 screw in the rail's FRONT (viewer-side) slot, a key
rib in the slot opening, and an arm about 38 mm forward. The arm ends in a U pocket, tilted 71 degrees up at the ring centre, that the channel
slides into from the end along the rail (the pocket is open at both ends of the bracket). Two small lips over the channel's top corners hold it in
the pocket; no screws and no ties. A cut-to-length 1 m channel is slid through all the brackets before the clamp screws are tightened.
The strip leads leave at the X = -60 end and run along the rail's front face in a groove across the back of each plate (below the slot opening,
under the brackets), towards the electronics box. The front slot stays free apart from each bracket's T-nut. The spot holder (led_spot_holder.py) is
kept as it was.

World frame, as the main script: wall plane Y = 0, viewer on +Y, X along the rail, rail bottom Z = 0.
Usage (from the repo root):  python3 cad/src/led_strip_bracket.py [--check] [--up y|z]
Writes cad/out/spinning-mirror/led-strip-bracket/ (assembly STEP, parts/<print|print_ready|purchase>/), previews in
cad/media/previews/led-strip-bracket/ and bom/spinning-mirrors/bom-led-strip-bracket.csv. Does not touch the main script or the spot holder.
"""
import argparse
import csv
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import led_spot_holder as sp                    # noqa: E402  (clamp helpers and the imported main build; the spot holder is not changed)
wr, sm, u = sp.wr, sp.sm, sp.u
box, cylz, cyly = sm.box, sm.cylz, sm.cyly
CAD = HERE.parent
OUTD = CAD / "out" / "spinning-mirror" / "led-strip-bracket"
PARTS = OUTD / "parts"
IMG = CAD / "media" / "previews" / "led-strip-bracket"
BOMF = CAD.parent / "bom" / "spinning-mirrors" / "bom-led-strip-bracket.csv"
PRINT_C = sm.PRINT_C

# ------------------------------------------------------------------ parameters (mm)
Y_R, ZC_RING, N, PITCH = wr.Y_R, wr.ZC, wr.N, wr.PITCH
Y_F = Y_R + 10.0                                  # rail front face
SLOT_Z = 10.0
BRACKET_X = tuple(k * PITCH for k in range(N))    # one bracket under each spindle; drop some for 4 to 5 (the channel spans up to about 280 mm unsupported)
# --- the channel: MEASURE when it arrives
CH_W, CH_H = 17.0, 8.0          # chosen channel (black aluminium surface profile, opal cover): outside width and total height including the cover. MEASURE the real parts on arrival
CH_WALL, CH_FLOOR = 1.2, 1.2    # MEASURE: channel side wall and floor thickness (only for the preview model)
CH_FLAT = False                 # True for a plain flat-back bar instead of a U channel: a flat bar CH_W wide and FLAT_T thick (strip stuck on it)
FLAT_T = 3.0                    # MEASURE (flat variant): bar thickness
STRIP_W, STRIP_T = 8.0, 0.4     # COB strip width and thickness (preview model only)
CH_X0, CH_L = -60.0, 820.0      # channel cut length and start: X = -60 to 760 (to be cut from the 1 m length)
STRIP_X0, STRIP_X1 = -55.0, 755.0   # the COB strip inside the channel, 5 mm short at each end; its 150 mm lead leaves at the X = -60 end
CH_CLR = 0.3                    # pocket clearance each side of the channel (printed pocket; the channel slides through it)
# --- bracket
PL_W, PL_T, PL_H = sp.PL_W, sp.PL_T, sp.PL_H     # clamp plate, as the spot holder
SCREW_D, SCREW_CB_D, SCREW_CB_DEPTH = sp.SCREW_D, sp.SCREW_CB_D, sp.SCREW_CB_DEPTH
KEY_RIB_L, KEY_RIB_W, KEY_RIB_H = sp.KEY_RIB_L, sp.KEY_RIB_W, sp.KEY_RIB_H
ARM_L, ARM_W, ARM_T = 38.0, 16.0, 6.0
BK_W = 24.0                     # bracket body length along the rail (the pocket runs through it)
WALL = 2.0                      # pocket side wall
BODY_EXTRA = 3.6                # body beyond the pocket walls on each side
LIP_OVER, LIP_T = 0.8, 0.4      # retaining lip: overhang over the channel's top corners, and the vertical flat before its 45 degree underside
LIP_GAP = 0.2                   # lip underside clear of the channel top
LED_Z0 = 14.0                   # height of the pocket floor centre above the rail bottom
TILT_DEG = 71.0                 # pocket floor angle up from horizontal; 71 aims the beam at the ring centre (the brief said about 75)
WIRE_W, WIRE_Z0, WIRE_Z1, WIRE_DEPTH = 5.0, 1.2, 6.4, 1.6   # groove across the plate back for the strip leads (two 22 AWG), below the slot opening

PHI = 90.0 - TILT_DEG
YC = Y_F + ARM_L
ZC0 = LED_Z0
CH_T = FLAT_T if CH_FLAT else CH_H              # height the pocket has to hold
WALL_H = CH_T + LIP_GAP + LIP_T + LIP_OVER       # pocket wall height, so the lip undersides sit just over the channel top
PW = CH_W / 2 + CH_CLR                           # pocket half width
BY = PW + WALL + BODY_EXTRA                      # body half width across the channel


def tilt(s):
    """Local frame (pocket floor centre at the origin, floor normal +Z, X along the rail) to world, bracket at X = 0."""
    return s.rotate((0, 0, 0), (1, 0, 0), PHI).translate((0, YC, ZC0))


def bracket():
    plate = box(-PL_W / 2, PL_W / 2, Y_F, Y_F + PL_T, 0, PL_H)
    arm = box(-ARM_W / 2, ARM_W / 2, Y_F + PL_T - 1.0, YC, 0, ARM_T)
    body = tilt(box(-BK_W / 2, BK_W / 2, -BY, BY, -60.0, WALL_H)).intersect(box(-BK_W, BK_W, Y_F, YC + 60, 0, 80))
    b = plate.union(arm).union(body)
    b = b.cut(tilt(box(-BK_W, BK_W, -PW, PW, 0.0, WALL_H + 1.0)))                          # U pocket, open at both ends
    for sy in (-1, 1):                                                                      # retaining lips: flat top, 45 degree underside so they print
        zt, yw = WALL_H, PW
        pts = [(sy * yw, zt), (sy * (yw - LIP_OVER), zt), (sy * (yw - LIP_OVER), zt - LIP_T), (sy * yw, zt - LIP_T - LIP_OVER)]
        lip = cq.Workplane("YZ", origin=(-BK_W / 2, 0, 0)).polyline(pts).close().extrude(BK_W)
        b = b.union(tilt(lip))
    # clamp, as the spot holder: key rib in the slot opening, M5 through the plate with a recessed head, strip-lead groove across the back
    b = b.union(box(-KEY_RIB_L / 2, KEY_RIB_L / 2, Y_F - KEY_RIB_H, Y_F, SLOT_Z - KEY_RIB_W / 2, SLOT_Z + KEY_RIB_W / 2))
    b = b.cut(sp.tear_y(SCREW_D / 2, Y_F - KEY_RIB_H - 1, Y_F + PL_T + 1, 0, SLOT_Z))
    b = b.cut(sp.tear_y(SCREW_CB_D / 2, Y_F + PL_T - SCREW_CB_DEPTH, Y_F + PL_T + 1, 0, SLOT_Z))
    b = b.cut(box(-PL_W / 2 - 1, PL_W / 2 + 1, Y_F - 0.01, Y_F + WIRE_DEPTH, WIRE_Z0, WIRE_Z1))
    return b


def channel_ph():
    """Preview model of the channel, in the world frame of the first bracket (X along the rail), the strip's face towards the beam."""
    if CH_FLAT:
        c = box(CH_X0, CH_X0 + CH_L, -CH_W / 2, CH_W / 2, 0, FLAT_T)
        top = FLAT_T
    else:
        c = box(CH_X0, CH_X0 + CH_L, -CH_W / 2, CH_W / 2, 0, CH_H).cut(box(CH_X0 - 1, CH_X0 + CH_L + 1, -CH_W / 2 + CH_WALL, CH_W / 2 - CH_WALL, CH_FLOOR, CH_H + 1))
        top = CH_FLOOR
    return tilt(c), top


def strip_ph(top):
    x0, x1 = STRIP_X0, STRIP_X1
    return tilt(box(x0, x1, -STRIP_W / 2, STRIP_W / 2, top, top + STRIP_T))


def build_set():
    parts = []
    for x in BRACKET_X:
        parts.append((f"print_strip_bracket_{int(x)}", sm._shape(bracket().translate((x, 0, 0))), PRINT_C, "led", "print"))
    ch, top = channel_ph()
    parts.append(("placeholder_led_channel", sm._shape(ch), "#b8bec6", "led", "purchase"))
    parts.append(("placeholder_cob_strip", sm._shape(strip_ph(top)), "#ffd27a", "led", "purchase"))
    return parts


def report():
    d = (-math.cos(math.radians(TILT_DEG)), math.sin(math.radians(TILT_DEG)))
    p0 = (YC + d[0] * (CH_T / 2), ZC0 + d[1] * (CH_T / 2))                 # strip centre
    miss = p0[0] + d[0] / d[1] * (ZC_RING - p0[1]) - Y_R
    ang = lambda z, y: math.degrees(math.atan2(z - p0[1], p0[0] - y))
    lo, hi = ang(ZC_RING - wr.R_OUT, Y_R), ang(ZC_RING + wr.R_OUT, Y_R)
    print(f"Bracket: arm {ARM_L:.0f} mm, pocket floor {TILT_DEG:.0f} deg, channel centre at Y {p0[0]:.1f} (rail front {Y_F:.0f}), Z {p0[1]:.1f}; {len(BRACKET_X)} brackets")
    print(f"  beam axis passes the ring centre height {abs(miss):.1f} mm {'in front of' if miss > 0 else 'behind'} the ring centre; "
          f"the ring spans {lo:.0f} to {hi:.0f} degrees above horizontal from the strip (axis {TILT_DEG:.0f}), so it sits within about {max(abs(lo - TILT_DEG), abs(hi - TILT_DEG)):.0f} deg of the axis: well inside a 120 deg COB beam")
    print(f"  pocket {2 * PW:.1f} wide x {WALL_H:.1f} high for a {CH_W:.0f} x {CH_T:.0f} channel; bracket {BK_W:.0f} mm long; "
          f"M5 x 8: {8.0 - (PL_T - SCREW_CB_DEPTH + KEY_RIB_H):.1f} mm beyond the rib tip, slot floor {6.1 - KEY_RIB_H:.1f} mm below it")


def print_oriented(s):
    bb = s.BoundingBox()
    return s.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def export_all(yup):
    for sub in ("print", "print_ready", "purchase"):
        d = PARTS / sub
        d.mkdir(parents=True, exist_ok=True)
        for old in list(d.glob("*.step")):
            old.unlink()

    def put(nm, s, ready=None):
        proc = "print" if nm.startswith("print_") else "purchase"
        sh = s.rotate((0, 0, 0), (1, 0, 0), -90) if yup else s
        u.write_step(nm, sh, PARTS / proc / f"{nm}.step")
        if proc == "print":
            u.write_step(nm, print_oriented(ready if ready is not None else s), PARTS / "print_ready" / f"{nm}.step")
    put("print_strip_bracket", sm._shape(bracket()))
    ch, top = channel_ph()
    put("placeholder_led_channel", sm._shape(ch))
    put("placeholder_cob_strip", sm._shape(strip_ph(top)))
    print("Wrote part STEP files to", PARTS)


def write_bom():
    BOMF.parent.mkdir(parents=True, exist_ok=True)
    k = len(BRACKET_X)
    rows = [("process", "item", "qty", "note"),
            ("print", "Strip bracket, ASA-CF, as modelled (flat underside on the bed, no supports; teardrop screw holes)", k, "one per spindle X on the rail's front slot; the channel slides through the U pockets"),
            ("buy", "Black aluminium surface-mount LED profile with opal diffuser cover, 17 x 8 mm outside, 1 m", 1, "cut to 820 mm (X = -60 to 760); measure the real inner width and lips and set CH_WALL etc. in led_strip_bracket.py"),
            ("buy", "24 V warm white 3000 K COB LED strip, 8 mm wide, 528 LEDs/m, 1 m with a 150 mm lead", 1, "cut to about 810 mm and stuck in the channel; the lead leaves at the X = -60 end"),
            ("buy", "M5 slide-in T-nut for 2020", k, "front slot"),
            ("buy", "M5 x 8 socket cap screw", k, "head sits in the 10 mm counterbore")]
    with open(BOMF, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print("Wrote", BOMF)


def run_check():
    report()
    print("printed part is a single solid:", len(sm._shape(bracket()).Solids()) == 1)
    wr.build()
    total = 0
    for seed in range(3):
        P = wr.all_parts(wr.poses_same_angle(seed))
        LED = build_set()
        names = {p[0] for p in LED}
        bad = [b for b in sm.clashes(P + LED, only_with=names) if not (b[0] in names and b[1] in names)]
        total += len(bad)
        if bad:
            print(f"seed {seed}: {len(bad)} clashes with the piece", bad[:8])
    print("brackets, channel and strip against the rest, 3 random tumble poses:", total)
    # channel against the brackets: it should only touch the pocket floor and lips by design (a fit, not an overlap)
    LED = build_set()
    inside = [b for b in sm.clashes(LED, tol=0.5)]
    print("overlaps between channel/strip and brackets (a clearance fit should show none):", inside or "none")
    # the channel must not sit in the box screws or the bottom-slot cables: nothing of it is below Z = 0
    bb = sm._shape(channel_ph()[0]).BoundingBox()
    print(f"channel extent: Y {bb.ymin:.0f} to {bb.ymax:.0f}, Z {bb.zmin:.1f} to {bb.zmax:.1f} (rail front {Y_F:.0f}, bottom slot below Z = 0)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--up", choices=("y", "z"), default="y")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        run_check()
        return
    report()
    OUTD.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    export_all(a.up == "y")
    write_bom()
    wr.build()
    P = wr.all_parts(wr.poses_same_angle(3)) + build_set()
    root = cq.Assembly(name="led_strip_bar")
    for nm, s, col, grp, _ in P:
        if grp == "led" or nm.startswith("r1_rail"):
            root.add(s.rotate((0, 0, 0), (1, 0, 0), -90) if a.up == "y" else s, name=nm, color=sm.cqc(col))
    root.save(str(OUTD / "led-strip-bracket-assembly.step"))
    sm.render(P, IMG / "overview.png", [(12, 64, "LED strip bar on the rail's front slot")], box_=(-100, 800, 0, 160, -10, 260), zoom=1.6,
              only=("r1_rail", "print_strip", "placeholder_led", "placeholder_cob", "print_spindle_block", "r1u"))
    sm.render(P, IMG / "bracket-closeup.png", [(22, 55, "Bracket, channel and strip under unit 1"), (0, 180, "Side view: pocket tilted at the ring centre")],
              box_=(-45, 45, 50, 150, -5, 60), zoom=1.1, only=("r1_rail", "print_strip_bracket_0", "placeholder_led", "placeholder_cob"))
    print("Wrote", OUTD / "led-strip-bracket-assembly.step", "and previews in", IMG)


if __name__ == "__main__":
    main()
