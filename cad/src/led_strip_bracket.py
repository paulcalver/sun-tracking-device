#!/usr/bin/env python3
"""Bracket for a continuous LED strip bar in front of the 100 mm six-mirror wall piece (CadQuery). Draft: the aluminium LED channel has not been
ordered, so its cross-section is a set of named constants (marked MEASURE) at the top.

One 24 V warm-white COB strip fills the full 870 mm rail width (X = -85 to 785) in a black aluminium surface-mount LED channel (17 x 8 mm, opal
diffuser cover; profile drawing: 12 mm inner width, small clip grooves low on the outer sides). Printed ASA-CF brackets hold it out in front of the
mirrors: a bespoke LEFT bracket that hides the strip lead, a RIGHT bracket that is its mirror image (same size, no end stop, so the channel slides in
through it) and standard brackets in the middle (STD_X). Each bracket reuses the spot holder's clamp: a back plate on an M5 slide-in T-nut and an M5 x 8 screw in the rail's FRONT
(viewer-side) slot, a key rib in the slot opening, and an arm 58 mm forward (room for an L-key at the screw). The arm ends in a U pocket, tilted 63 degrees up at the ring
centre, that the channel slides into along the rail (the pocket is open at the right-hand side of every bracket and ends in a stop at the left
bracket). Two small lips over the channel's top corners hold it in the pocket; no screws and no ties. The cut channel is slid in from the right
through all the brackets before the clamp screws are tightened.
The strip's 150 mm lead leaves the channel at the left end and is hidden as far as the rail's end: it passes through a notch in the left bracket's end stop,
down a shaft and along a closed tunnel inside the arm, and leaves the arm's rear face at X = -87.5 (2.5 mm beyond the rail's left end), Z = 10, in free
air. From there it hangs round the end of the rail (about 24 mm across) and enters the REAR (wall-side) T-slot at its open end, alongside the motor
cables. That needs the back slot free: true for the desk variant (motor leads there); in the wall variant the standoff T-nuts fill it.
The air span and the entry to the back slot are not modelled.
The spot holder (led_spot_holder.py) is kept as it was.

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
STD_X = (175.0, 350.0, 525.0)                      # standard supports in the middle (spans of 175 to 248 mm between brackets)
LEFT_S = -60.0                                     # screw centre of the bespoke left bracket (its plate runs X = -78 to -45)
RIGHT_S = 2 * 350.0 - LEFT_S                        # screw centre of the right bracket: the left one mirrored about the middle of the rail (X = 350), so the two ends match
BRACKET_X = (LEFT_S,) + STD_X + (RIGHT_S,)
# --- the channel: MEASURE when it arrives
CH_W, CH_H = 17.0, 8.0          # chosen channel (black aluminium surface profile, opal cover): outside width and total height including the cover. MEASURE the real parts on arrival
CH_WALL, CH_FLOOR = 2.5, 1.0    # from the profile drawing (17 outside, 12 inside): side wall 2.5 and floor about 1 mm (preview model only; MEASURE)
CH_FLAT = False                 # True for a plain flat-back bar instead of a U channel: a flat bar CH_W wide and FLAT_T thick (strip stuck on it)
FLAT_T = 3.0                    # MEASURE (flat variant): bar thickness
STRIP_W, STRIP_T = 8.0, 0.4     # COB strip width and thickness (preview model only)
CH_X0, CH_L = -85.0, 870.0      # channel cut length and start: the full rail width, X = -85 to 785 (cut from the 1 m length)
STRIP_X0, STRIP_X1 = -80.0, 780.0   # the COB strip inside the channel, 5 mm short at each end; its 150 mm lead leaves at the left (X = -85) end
CH_CLR = 0.3                    # pocket clearance each side of the channel (printed pocket; the channel slides through it)
# --- bracket
PL_W, PL_T, PL_H = sp.PL_W, sp.PL_T, sp.PL_H     # clamp plate, as the spot holder
SCREW_D, SCREW_CB_D, SCREW_CB_DEPTH = sp.SCREW_D, sp.SCREW_CB_D, sp.SCREW_CB_DEPTH
KEY_RIB_L, KEY_RIB_W, KEY_RIB_H = sp.KEY_RIB_L, sp.KEY_RIB_W, sp.KEY_RIB_H
ARM_L, ARM_W, ARM_T = 58.0, 16.0, 6.0     # arm reach 58 mm: the body starts about 44 mm in front of the screw head, room for a 4 mm L-key (short leg 25 mm) to turn the M5 screw
BK_W = 24.0                     # bracket body length along the rail (the pocket runs through it)
WALL = 2.0                      # pocket side wall
BODY_EXTRA = 3.6                # body beyond the pocket walls on each side
LIP_OVER, LIP_T = 0.8, 0.4      # retaining lip: overhang over the channel's top corners, and the vertical flat before its 45 degree underside
LIP_GAP = 0.2                   # lip underside clear of the channel top
LED_Z0 = 22.0                   # height of the pocket floor centre above the rail bottom (the pocket body then clears the L-key's path at the screw, Z = 10)
TILT_DEG = 63.0                 # pocket floor angle up from horizontal; 63 aims the beam at the ring centre from the 58 mm arm (the earlier 38 mm arm needed 71; the brief said about 75)
# bespoke left bracket: end stop with a lead notch, shaft and closed tunnel through the arm and plate (all x are local, the screw centre = 0)
E_PL_X, E_ARM_X, E_BODY_X0 = (-18.0, 15.0), (-32.0, 15.0), -33.0   # plate, arm and body reach out to the left so the lead can turn in under the channel end
E_ARM_T, E_TUN_BLOCK_X1 = 14.0, -22.0                             # the arm is 14 mm thick only from its outer end to this x (the tunnel, 3.5 high, sits at mid height, closed above and below); elsewhere it is 6 mm
CH_END = -25.0                                                    # local x of the channel's left end (= global X -85) and of the end stop's inner face
TUN_W, TUN_H, TUN_Z = 4.4, 3.5, 10.0                              # tunnel size (two thin leads side by side) and height; Z 10 is the slot centre
TUN_X_SHAFT = -27.5                                                # x of the shaft and the run: 2.5 mm beyond the rail's end (global X -87.5), so the wires leave the arm in free air and drop round the end of the rail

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
    # clamp, as the spot holder: key rib in the slot opening, M5 through the plate with a recessed head
    b = b.union(box(-KEY_RIB_L / 2, KEY_RIB_L / 2, Y_F - KEY_RIB_H, Y_F, SLOT_Z - KEY_RIB_W / 2, SLOT_Z + KEY_RIB_W / 2))
    b = b.cut(sp.tear_y(SCREW_D / 2, Y_F - KEY_RIB_H - 1, Y_F + PL_T + 1, 0, SLOT_Z))
    b = b.cut(sp.tear_y(SCREW_CB_D / 2, Y_F + PL_T - SCREW_CB_DEPTH, Y_F + PL_T + 1, 0, SLOT_Z))
    return b


def bracket_left(closed=True):
    """Bespoke end bracket (the left one; the right one is its mirror image): standard clamp and pocket, an end stop at the channel end and a hidden lead path to the rail's front slot.
    closed=False leaves the end stop out, so the channel can be slid in through that end (the right bracket)."""
    plate = box(E_PL_X[0], E_PL_X[1], Y_F, Y_F + PL_T, 0, PL_H)
    arm = box(E_ARM_X[0], E_ARM_X[1], Y_F + PL_T - 1.0, YC, 0, ARM_T).union(box(E_ARM_X[0], E_TUN_BLOCK_X1, Y_F + PL_T - 1.0, YC, 0, E_ARM_T))   # 6 mm slab, thick only round the tunnel, so the L-key can reach the screw
    body = tilt(box(E_BODY_X0, BK_W / 2, -BY, BY, -60.0, WALL_H)).intersect(box(-60, 60, Y_F, YC + 60, 0, 80))
    b = plate.union(arm).union(body)
    px0 = CH_END if closed else E_BODY_X0 - 1.0
    b = b.cut(tilt(box(px0, BK_W, -PW, PW, 0.0, WALL_H + 1.0)))                          # pocket from the end stop (or through the end, for the right bracket) to the open inner side
    for sy in (-1, 1):
        zt, yw = WALL_H, PW
        pts = [(sy * yw, zt), (sy * (yw - LIP_OVER), zt), (sy * (yw - LIP_OVER), zt - LIP_T), (sy * yw, zt - LIP_T - LIP_OVER)]
        b = b.union(tilt(cq.Workplane("YZ", origin=(CH_END, 0, 0)).polyline(pts).close().extrude(BK_W / 2 - CH_END)))
    b = b.union(box(-KEY_RIB_L / 2, KEY_RIB_L / 2, Y_F - KEY_RIB_H, Y_F, SLOT_Z - KEY_RIB_W / 2, SLOT_Z + KEY_RIB_W / 2))
    b = b.cut(sp.tear_y(SCREW_D / 2, Y_F - KEY_RIB_H - 1, Y_F + PL_T + 1, 0, SLOT_Z))
    b = b.cut(sp.tear_y(SCREW_CB_D / 2, Y_F + PL_T - SCREW_CB_DEPTH, Y_F + PL_T + 1, 0, SLOT_Z))
    # hidden lead path: notch in the end stop, vertical shaft, then a run back along -Y inside the arm; the wires leave the arm's rear face in free air beyond the rail end
    zl, zh = TUN_Z - TUN_H / 2, TUN_Z + TUN_H / 2
    b = b.cut(tilt(box(TUN_X_SHAFT - TUN_W / 2, CH_END + 0.01, -TUN_W / 2, TUN_W / 2, -1.0, 4.0)))
    b = b.cut(box(TUN_X_SHAFT - TUN_W / 2, TUN_X_SHAFT + TUN_W / 2, YC - TUN_W / 2, YC + TUN_W / 2, zl, ZC0 + 1.0))
    b = b.cut(box(TUN_X_SHAFT - TUN_W / 2, TUN_X_SHAFT + TUN_W / 2, Y_F + PL_T - 2.0, YC + TUN_W / 2, zl, zh))   # run back along -Y inside the arm, out of its rear face (beyond the rail's end) into free air
    return b


def bracket_right():
    return bracket_left(closed=False).mirror("YZ")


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
    parts.append(("print_strip_bracket_left", sm._shape(bracket_left().translate((LEFT_S, 0, 0))), PRINT_C, "led", "print"))
    parts.append(("print_strip_bracket_right", sm._shape(bracket_right().translate((RIGHT_S, 0, 0))), PRINT_C, "led", "print"))
    for x in STD_X:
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
    print(f"Bracket: arm {ARM_L:.0f} mm, pocket floor {TILT_DEG:.0f} deg, channel centre at Y {p0[0]:.1f} (rail front {Y_F:.0f}), Z {p0[1]:.1f}; {len(BRACKET_X)} brackets (left and right ends mirrored, {len(STD_X)} standard), strip {STRIP_X1 - STRIP_X0:.0f} mm in a {CH_L:.0f} mm channel")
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
    put("print_strip_bracket_left", sm._shape(bracket_left()))
    put("print_strip_bracket_right", sm._shape(bracket_right()))
    ch, top = channel_ph()
    put("placeholder_led_channel", sm._shape(ch))
    put("placeholder_cob_strip", sm._shape(strip_ph(top)))
    print("Wrote part STEP files to", PARTS)


def write_bom():
    BOMF.parent.mkdir(parents=True, exist_ok=True)
    k = len(BRACKET_X)
    rows = [("process", "item", "qty", "note"),
            ("print", "Strip bracket, standard, ASA-CF, as modelled (flat underside on the bed, no supports; teardrop screw holes)", len(STD_X), "middle supports at X = 175, 350, 525; the channel slides through the U pockets"),
            ("print", "Strip bracket, end, left, ASA-CF, as modelled", 1, "end stop with a hidden lead tunnel in the arm; the wires leave in free air past the rail end and go round into the rear slot; plate X = -78 to -45"),
            ("print", "Strip bracket, end, right (mirror image of the left, no end stop), ASA-CF, as modelled", 1, "the channel slides in through its open end; same size as the left, with the same tunnel for a lead from that end; plate X = 745 to 778"),
            ("buy", "Black aluminium surface-mount LED profile with opal diffuser cover, 17 x 8 mm outside, 1 m", 1, "cut to 870 mm (X = -85 to 785); measure the real inner width and lips and set CH_WALL etc. in led_strip_bracket.py"),
            ("buy", "24 V warm white 3000 K COB LED strip, 8 mm wide, 528 LEDs/m, 1 m with a 150 mm lead", 1, "cut to about 860 mm (X = -80 to 780) and stuck in the channel; the 150 mm lead leaves at the X = -85 end and is hidden in the left bracket"),
            ("buy", "M5 slide-in T-nut for 2020", k, "front slot"),
            ("buy", "M5 x 8 socket cap screw", k, "head sits in the 10 mm counterbore")]
    with open(BOMF, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print("Wrote", BOMF)


def run_check():
    report()
    print("printed parts are single solids (standard, left, right):", len(sm._shape(bracket()).Solids()) == 1, len(sm._shape(bracket_left()).Solids()) == 1, len(sm._shape(bracket_right()).Solids()) == 1)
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
    # L-key at the clamp screw: a 4 mm key, short leg 25 mm along the screw axis, long leg 90 mm swung round the axis; report which swing angles are free
    wr.build()
    P0 = wr.all_parts([(0.0, 0.0)] * N)
    allp = [(n, sh) for n, sh, *_ in P0 + build_set()]
    h = Y_F + PL_T - SCREW_CB_DEPTH
    for X, nm in ((STD_X[1], "middle bracket"), (LEFT_S, "left end bracket"), (RIGHT_S, "right end bracket")):
        free = []
        for ang in range(0, 360, 15):
            short = cq.Solid.makeCylinder(2.0, 25.0, cq.Vector(X, h, SLOT_Z), cq.Vector(0, 1, 0))
            d = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
            long_ = cq.Solid.makeCylinder(2.0, 90.0, cq.Vector(X, h + 25.0, SLOT_Z), cq.Vector(d[0], 0, d[1]))
            bad = False
            for c in (short, long_):
                bb = c.BoundingBox()
                for n, sh in allp:
                    t = sh.BoundingBox()
                    if t.xmax < bb.xmin or t.xmin > bb.xmax or t.ymax < bb.ymin or t.ymin > bb.ymax or t.zmax < bb.zmin or t.zmin > bb.zmax:
                        continue
                    try:
                        if sh.intersect(c).Volume() > 0.5:
                            bad = True
                            break
                    except Exception:
                        bad = True
                        break
                if bad:
                    break
            if not bad:
                free.append(ang)
        print(f"L-key at the {nm} (angle 0 = +X, 90 = up): free long-leg angles", free or "none")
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
    sm.render(P, IMG / "overview.png", [(12, 64, "LED strip bar on the rail's front slot")], box_=(-110, 810, 0, 160, -10, 260), zoom=1.6,
              only=("r1_rail", "print_strip", "placeholder_led", "placeholder_cob", "print_spindle_block", "r1u"))
    sm.render(P, IMG / "bracket-closeup.png", [(24, 35, "Bespoke left bracket at the rail's left end"), (0, 180, "Side view: pocket tilted at the ring centre")],
              box_=(-100, 0, 50, 150, -5, 60), zoom=1.1, only=("r1_rail", "print_strip_bracket_left", "placeholder_led", "placeholder_cob"))
    print("Wrote", OUTD / "led-strip-bracket-assembly.step", "and previews in", IMG)


if __name__ == "__main__":
    main()
