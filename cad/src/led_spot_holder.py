#!/usr/bin/env python3
"""LED spot holder for the 100 mm six-mirror wall piece (CadQuery). Draft: the LED star and the lens have not arrived, so every size
that depends on them is a named constant below (marked MEASURE) and the numbers are placeholders from the listings.

One identical printed holder per mirror (ASA-CF), clamped by an M5 slide-in T-nut into the rail's FRONT (viewer-side) T-slot, under each spindle.
The front slot is free in the main model: the spindle blocks use the top slot, the standoffs the back slot, the electronics box, the desk feet and
the motor cables the bottom slot, and the motor bracket sits on the top.
A short arm reaches forward and ends in a cradle whose face is tilted up toward the ring centre. The 20 mm LED star sits in a recess in the cradle
face. A separate printed lens collar (two M3 screws into heat-set inserts) clamps the star and holds the 13 mm PMMA lens, keyed to the lens notches;
spacer rings under the lens set the lens-to-LED distance.

World frame, as the main script: wall plane Y = 0, viewer on +Y, X along the rail, rail bottom Z = 0. Holder k sits at X = k * 140.
Usage (from the repo root):  python3 cad/src/led_spot_holder.py [--check] [--up y|z]
Writes cad/out/spinning-mirror/led-spot-holder/ (assembly STEP, parts/<print|print_ready|purchase>/), previews in
cad/media/previews/led-spot-holder/ and bom/spinning-mirrors/bom-led-spot-holder.csv. Does not touch the main script or its outputs.
"""
import argparse
import csv
import math
import random
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv
sys.argv = [_argv[0], "--mirror100"]            # the main script reads its variant from argv at import time: ask for the six-mirror 100 mm build
import spinning_mirror_wall_row_50 as wr        # noqa: E402  (rail, units and clash check of the main build; imported, not edited)
sys.argv = _argv
import spinning_mirror as sm                    # noqa: E402
import spinning_mirror_150_nema17 as u          # noqa: E402

box, cylz, cylx, cyly = sm.box, sm.cylz, sm.cylx, sm.cyly
CAD = HERE.parent
OUTD = CAD / "out" / "spinning-mirror" / "led-spot-holder"
PARTS = OUTD / "parts"
IMG = CAD / "media" / "previews" / "led-spot-holder"
BOMF = CAD.parent / "bom" / "spinning-mirrors" / "bom-led-spot-holder.csv"
PRINT_C = sm.PRINT_C

# ------------------------------------------------------------------ parameters (mm)
# --- from the main model
Y_R, ZC_RING, N, PITCH = wr.Y_R, wr.ZC, wr.N, wr.PITCH      # spindle line, ring centre height, units, pitch
Y_F = Y_R + 10.0                                            # rail front face
SLOT_Z = 10.0                                               # front slot centre height on the rail
# --- parts that have not arrived: MEASURE these (placeholders from the listings)
STAR_D = 20.0            # MEASURE: LED star outside diameter (a 20 mm hex-ish star, 6 slots)
STAR_T = 1.6             # MEASURE: aluminium star thickness
EMIT_H = 1.0             # MEASURE: emitter height above the star face (flat 3535-style package)
LENS_D, LENS_H = 12.0, 10.0     # MEASURE: the 60 degree lens (listing photo): skirt outside diameter 12, overall height 10. The earlier 30/15 degree lens is 13 x 9.5
LENS_SKIRT_H, LENS_DOME_D = 6.0, 9.5   # MEASURE: height of the cylindrical skirt under the dome, and the dome diameter (estimated from the photo)
NOTCH_H = 2.8            # MEASURE: height of the two rectangular notches cut in the bottom of the skirt (estimated from the photo)
LENS_BORE = 8.05         # MEASURE: bore in the lens underside (must clear the emitter)
KEY_W, KEY_H = 3.0, 0.7  # MEASURE: lens notch width (about 3 mm in the photo) and how far the key may stand into the skirt wall; the collar bore carries a short key at each notch (two, 180 degrees apart)
KEY_ANG = 0.0            # MEASURE: where the notches sit around the lens, degrees from the cradle's X axis (the star pads decide)
M3_PILOT = u.INSERT_D    # heat-set insert hole for the two collar screws (as the electronics box)
# --- clamp to the rail
PL_W, PL_T, PL_H = 24.0, 5.0, 19.0          # back plate: along the rail, thickness, height (19, so it stays clear of the block seat at Z = 20)
SCREW_CB_D, SCREW_CB_DEPTH, SCREW_D = 10.0, 2.5, 5.5     # M5 clearance and head counterbore (M5 x 8: the tip stops about 0.6 mm short of the slot floor, 3.7 mm into the T-nut)
KEY_RIB_L, KEY_RIB_W, KEY_RIB_H = 14.0, 5.8, 1.6         # key rib in the 6.2 mm slot opening, as the desk foot
# --- arm and cradle
ARM_L, ARM_W, ARM_T = 38.0, 16.0, 6.0       # arm reach from the rail face, width along the rail, thickness (flat underside on the bed)
CR = 17.5                                   # cradle radius
LED_Z0 = 14.0                               # height of the cradle face centre above the rail bottom
TILT_DEG = 71.0                             # cradle face angle up from horizontal; 71 aims the beam at the ring centre (brief: about 75)
STAR_GAP = 0.2                              # recess wall clearance round the star
CLAMP = 0.1                                 # the star stands this much proud, so the collar clamps it
ALU_BACK_T = 0.0                            # extra recess depth for an optional thin aluminium backing disc under the star (0 = none)
HS_W, HS_L, HS_H = 8.0, 8.0, 5.0            # MEASURE: the small heatsinks (8 x 8 mm footprint; the height 5 mm is a guess), stuck to the back of the star
HS_N, HS_GAP, HS_CLR = 2, 0.5, 0.3          # how many (side by side along the cradle's X), gap between them, clearance round them in the window (0 sinks = no window)
SCR_R = 13.5                                # collar screw radius (outside the star), at +-X of the cradle
WIRE_W = 3.4                                # wire slot (two 1.2 mm leads)
# --- lens collar
COL_BASE, COL_H, COL_TUBE_OD = 2.5, LENS_SKIRT_H + 1.0, 18.0      # base plate thickness, overall height, tube outside diameter
COL_EAR_L, COL_EAR_W, COL_BASE_D = 2 * (SCR_R + 3.0), 9.0, 22.0
BORE_CLR = 0.2                                      # collar bore over the lens OD
SPACERS = (1.0, 2.0, 3.0)                           # spacer ring thicknesses to print (lens lifted by one of them, or a stack)
SPACER_ID = 9.0                                     # ring bore: clears the emitter and the lens bore

PHI = 90.0 - TILT_DEG                       # rotation about X that turns local +Z (the cradle face normal) into the beam direction
YC = Y_F + ARM_L                            # cradle face centre
ZC0 = LED_Z0
STAR_REC = STAR_T + ALU_BACK_T - CLAMP      # recess depth


def D():
    return (0.0, -math.cos(math.radians(TILT_DEG)), math.sin(math.radians(TILT_DEG)))       # unit beam direction (Y towards the wall, Z up)


def tilt(s):
    """Local frame (cradle face centre at the origin, face normal +Z) to world, holder at X = 0."""
    return s.rotate((0, 0, 0), (1, 0, 0), PHI).translate((0, YC, ZC0))


def tear_y(r, y0, y1, x, z):
    """Hole along Y with a 45 degree roof (the plate stands on its edge, so a round hole would bridge): circle plus a tangent triangle on top."""
    s = cyly(r, y0, y1, x, z)
    k = r * math.sqrt(0.5)
    tri = cq.Workplane("XZ", origin=(0, y1, 0)).polyline([(x - k, z + k), (x + k, z + k), (x, z + r * math.sqrt(2))]).close().extrude(y1 - y0)
    return s.union(tri)


# ------------------------------------------------------------------ parts
def holder():
    plate = box(-PL_W / 2, PL_W / 2, Y_F, Y_F + PL_T, 0, PL_H)
    arm = box(-ARM_W / 2, ARM_W / 2, Y_F + PL_T - 1.0, YC, 0, ARM_T)
    # cradle: a tilted cylinder cut off at the cradle face and at the bed plane
    body = tilt(cyl_local(CR, -60.0, 0.0)).intersect(box(-CR - 1, CR + 1, YC - CR - 1, YC + CR + 1, 0, 80))
    h = plate.union(arm).union(body)
    # LED star recess, open to the face, with the wire slot out of the rear edge
    h = h.cut(tilt(cyl_local(STAR_D / 2 + STAR_GAP, -STAR_REC, 1.0)))
    h = h.cut(tilt(cq.Workplane("XY").box(WIRE_W, CR + 2.0, STAR_REC + 1.0, centered=(True, False, False)).translate((0, -CR - 2.0 + 0.0, -STAR_REC))))
    if HS_N > 0:                                                                            # window through the cradle behind the star, open to the underside, so the sinks hang in free air
        wx, wy = HS_N * HS_W + (HS_N - 1) * HS_GAP + 2 * HS_CLR, HS_L + 2 * HS_CLR
        h = h.cut(tilt(box(-wx / 2, wx / 2, -wy / 2, wy / 2, -80.0, -STAR_REC + 0.01)))
    for sx in (-1, 1):                                                                      # heat-set inserts for the two collar screws
        h = h.cut(tilt(cyl_local(M3_PILOT / 2, -8.0, 1.0, sx * SCR_R, 0.0)))
    # wire path: a groove along the arm top, a hole through the plate, a groove across the plate's back face under the rail
    zw = 3.6
    h = h.cut(box(-WIRE_W / 2, WIRE_W / 2, Y_F + PL_T - 0.5, YC - CR + 4.0, zw - 1.6, ARM_T + 1.0))
    h = h.cut(cyly(1.6, Y_F - 1.0, Y_F + PL_T + 1.0, 0, zw))
    h = h.cut(box(-PL_W / 2 - 1, PL_W / 2 + 1, Y_F - 0.01, Y_F + 1.6, zw - 1.6, zw + 1.6))
    # clamp: key rib in the slot opening, M5 through the plate (head recessed on the front)
    h = h.union(box(-KEY_RIB_L / 2, KEY_RIB_L / 2, Y_F - KEY_RIB_H, Y_F, SLOT_Z - KEY_RIB_W / 2, SLOT_Z + KEY_RIB_W / 2))
    h = h.cut(tear_y(SCREW_D / 2, Y_F - KEY_RIB_H - 1, Y_F + PL_T + 1, 0, SLOT_Z))
    h = h.cut(tear_y(SCREW_CB_D / 2, Y_F + PL_T - SCREW_CB_DEPTH, Y_F + PL_T + 1, 0, SLOT_Z))
    return h


def cyl_local(r, s0, s1, lx=0.0, ly=0.0):
    return cylz(r, s0, s1, lx, ly)


def collar():
    """Local frame: the clamping face is the XY plane at Z = 0, the tube points along +Z."""
    base = cylz(COL_BASE_D / 2, 0, COL_BASE).union(box(-COL_EAR_L / 2, COL_EAR_L / 2, -COL_EAR_W / 2, COL_EAR_W / 2, 0, COL_BASE))
    c = base.union(cylz(COL_TUBE_OD / 2, 0, COL_H))
    c = c.cut(cylz(LENS_D / 2 + BORE_CLR, -1, COL_H + 1))
    for a in (KEY_ANG, KEY_ANG + 180.0):                                                    # key in the bore for each lens notch
        k = box(LENS_D / 2 + BORE_CLR - KEY_H, LENS_D / 2 + BORE_CLR + 0.5, -KEY_W / 2, KEY_W / 2, 0, NOTCH_H - 0.3)     # short: it only has to enter the notch at the bottom of the skirt
        c = c.union(k.rotate((0, 0, 0), (0, 0, 1), a))
    for sx in (-1, 1):                                                                      # M3 screws, head recessed in the ear
        c = c.cut(cylz(1.7, -1, COL_BASE + 1, sx * SCR_R, 0)).cut(cylz(3.1, 1.2, COL_BASE + 1, sx * SCR_R, 0))
    c = c.cut(box(-WIRE_W / 2, WIRE_W / 2, -COL_BASE_D / 2 - 1, -STAR_D / 2, -1, 1.2))   # wires pass under the base through the same slot
    return c


def spacer(t):
    r = cylz(LENS_D / 2, 0, t).cut(cylz(SPACER_ID / 2, -1, t + 1))
    for a in (KEY_ANG, KEY_ANG + 180.0):
        r = r.cut(box(LENS_D / 2 - KEY_H - 0.3, LENS_D / 2 + 1, -(KEY_W + 0.3) / 2, (KEY_W + 0.3) / 2, -1, t + 1).rotate((0, 0, 0), (0, 0, 1), a))
    return r


def star_ph():
    s = cylz(STAR_D / 2, 0, STAR_T).union(box(-1.75, 1.75, -1.75, 1.75, STAR_T, STAR_T + EMIT_H))
    return s


def lens_ph(lift=0.0):
    sk = cylz(LENS_D / 2, 0, LENS_SKIRT_H).cut(cylz(LENS_BORE / 2, -1, LENS_H * 0.55))
    for a in (KEY_ANG, KEY_ANG + 180.0):
        sk = sk.cut(box(LENS_D / 2 - 2.0, LENS_D / 2 + 1, -KEY_W / 2, KEY_W / 2, -1, NOTCH_H).rotate((0, 0, 0), (0, 0, 1), a))
    dome = cylz(LENS_DOME_D / 2, LENS_SKIRT_H - 0.5, LENS_H).faces('>Z').edges().fillet(LENS_DOME_D / 2 - 0.5)
    return sk.union(dome).translate((0, 0, CLAMP + lift))


# ------------------------------------------------------------------ assembly
def local_stack(lift):
    """Everything that sits on the cradle face, in the local frame (face at Z = 0)."""
    return [("print_lens_collar", collar(), PRINT_C),
            ("placeholder_led_star", star_ph().translate((0, 0, -STAR_REC)), "#c9ccd0"),
            ("placeholder_lens", lens_ph(lift), "#9fd3ff")] + heatsinks()


def heatsinks():
    out = []
    for i in range(HS_N):
        x0 = -(HS_N * HS_W + (HS_N - 1) * HS_GAP) / 2 + i * (HS_W + HS_GAP)
        out.append((f"placeholder_heatsink_8x8_{i + 1}", box(x0, x0 + HS_W, -HS_L / 2, HS_L / 2, -STAR_REC - HS_H, -STAR_REC), "#b8bec6"))
    return out


def build_set(lift=0.0):
    parts = []
    for k in range(N):
        x = k * PITCH
        parts.append((f"print_led_holder_{k + 1}", sm._shape(holder().translate((x, 0, 0))), PRINT_C, "led", "print"))
        for nm, s, col in local_stack(lift):
            sh = tilt(s).translate((x, 0, 0))
            parts.append((f"{nm}_{k + 1}", sm._shape(sh), col, "led", "print" if nm.startswith("print_") else "purchase"))
        if lift > 0:
            pass
    return parts


def beam_cone(lift, half_deg, x):
    """Cone of light from the lens top to the ring centre height, as a solid for a clash test against the static parts."""
    d = D()
    top = LENS_H + lift + CLAMP
    p0 = (x, YC + d[1] * top, ZC0 + d[2] * top)
    ln = (ZC_RING - p0[2]) / d[2]
    r1 = LENS_D / 2 + ln * math.tan(math.radians(half_deg))
    return cq.Workplane(obj=cq.Solid.makeCone(LENS_D / 2, r1, ln, cq.Vector(*p0), cq.Vector(*d))), p0, ln, r1


def report(lift=0.0):
    d = D()
    top = LENS_H + lift + CLAMP
    p0 = (YC + d[1] * top, ZC0 + d[2] * top)
    to_c = (Y_R - p0[0], ZC_RING - p0[1])
    dist = math.hypot(*to_c)
    ang = math.degrees(math.atan2(to_c[1], -to_c[0]))
    miss = (p0[0] + d[1] * ((ZC_RING - p0[1]) / d[2])) - Y_R
    print(f"Holder: arm {ARM_L:.0f} mm, cradle face {TILT_DEG:.0f} deg, lens top at Y {p0[0]:.1f} (rail front {Y_F:.0f}), Z {p0[1]:.1f}; ring centre {dist:.0f} mm away at {ang:.0f} deg from horizontal")
    print(f"  beam axis passes the ring centre height {abs(miss):.1f} mm {'in front of' if miss > 0 else 'behind'} the ring centre; spot on the mirror: 60 deg lens {2 * (dist * math.tan(math.radians(30)) + LENS_D / 2):.0f} mm, 30 deg lens {2 * (dist * math.tan(math.radians(15)) + LENS_D / 2):.0f} mm (mirror 100 mm, ring 118 mm)")
    print(f"  lens top relative to the collar top: {LENS_H + 0.1 + 0.0 - COL_H:+.1f} mm with no spacer, {LENS_H + 0.1 + max(SPACERS) - COL_H:+.1f} mm with the {max(SPACERS):.0f} mm ring")
    print(f"  M5 x 8 reach: head seat to rib tip {PL_T - SCREW_CB_DEPTH + KEY_RIB_H:.1f} mm, leaves {8.0 - (PL_T - SCREW_CB_DEPTH + KEY_RIB_H):.1f} mm beyond the rib tip (slot lip {1.8} mm + T-nut about 4 mm; slot floor {6.1 - KEY_RIB_H:.1f} mm below the rib tip)")


def print_oriented(nm, s):
    if nm == "print_lens_collar":
        pass                                                         # modelled flange down, tube up
    bb = s.BoundingBox()
    return s.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def export_all(yup):
    for sub in ("print", "print_ready", "purchase"):
        d = PARTS / sub
        d.mkdir(parents=True, exist_ok=True)
        for old in list(d.glob("*.step")):
            old.unlink()

    def put(nm, s, local=None):
        proc = "print" if nm.startswith("print_") else "purchase"
        sh = s.rotate((0, 0, 0), (1, 0, 0), -90) if yup else s
        u.write_step(nm, sh, PARTS / proc / f"{nm}.step")
        if proc == "print":
            u.write_step(nm, print_oriented(nm, local if local is not None else s), PARTS / "print_ready" / f"{nm}.step")
    put("print_led_holder", sm._shape(holder()))
    put("print_lens_collar", sm._shape(tilt(collar())), sm._shape(collar()))
    for t in SPACERS:
        nm = f"print_lens_spacer_{str(t).replace('.', 'p')}mm"
        put(nm, sm._shape(spacer(t)), sm._shape(spacer(t)))
    put("placeholder_led_star", sm._shape(tilt(star_ph().translate((0, 0, -STAR_REC)))))
    put("placeholder_lens", sm._shape(tilt(lens_ph(0.0))))
    for nm, sh, _ in heatsinks():
        put(nm, sm._shape(tilt(sh)))
    print("Wrote part STEP files to", PARTS)


def write_bom():
    BOMF.parent.mkdir(parents=True, exist_ok=True)
    rows = [("process", "item", "qty", "note"),
            ("print", "LED holder, ASA-CF, as modelled (plate edge on the bed, no supports; teardrop screw holes)", N, "one per mirror, X = unit X on the rail's front slot"),
            ("print", "Lens collar, ASA-CF, flange down", N, "two M3 screws; the bore keys must match the lens notches"),
            ("print", "Lens spacer rings 1 / 2 / 3 mm", f"{N} of each size to start", "stack under the lens to set the lens-to-LED distance"),
            ("buy", "Heatsink 8 x 8 mm, self-adhesive", HS_N * N, f"{HS_N} per star, stuck to the back of the star through the window in the cradle"),
            ("buy", "M5 slide-in T-nut for 2020", N, "front slot"),
            ("buy", "M5 x 8 socket cap screw", N, "head sits in the 10 mm counterbore"),
            ("buy", "M3 x 8 screw + M3 heat-set insert (the box inserts)", 2 * N, "collar to cradle"),
            ("buy", "LED 3 W warm white on 20 mm star", N, "measure on arrival, see the constants at the top of led_spot_holder.py"),
            ("buy", "PMMA lens 12 mm, 60 deg (the 13 mm 30 / 15 deg lenses also fit with the constants changed)", N, "measure the OD, height, bore and notches on arrival")]
    with open(BOMF, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print("Wrote", BOMF)


def run_check(lift):
    report(lift)
    solid = [(nm, len(sm._shape(s).Solids())) for nm, s in (("holder", holder()), ("collar", collar())) if len(sm._shape(s).Solids()) != 1]
    print("printed parts that are not a single solid:", solid or "none")
    wr.build()
    total = 0
    for seed in range(3):
        P = wr.all_parts(wr.poses_same_angle(seed))
        LED = build_set(lift)
        names = {p[0] for p in LED}
        bad = sm.clashes(P + LED, only_with=names)
        bad = [b for b in bad if not (b[0] in names and b[1] in names)]
        total += len(bad)
        if bad:
            print(f"seed {seed}: {len(bad)} clashes with the piece", bad[:8])
    print("holder, collar, star and lens against the rest, 3 random tumble poses:", total)
    # between the holders and the star/lens themselves: collar over the star, lens inside the collar
    LED = build_set(lift)
    internal = [b for b in sm.clashes(LED, tol=0.5) if b[0].endswith("_1") and b[1].endswith("_1")]
    print("clashes inside one holder set (the lens in the collar bore is a fit, not a clash):", internal or "none")
    # light cone against the static parts (not the ring itself, which is the target)
    P = wr.all_parts([(0.0, 0.0)] * N)
    for half in (30.0, 15.0):
        hit = []
        for k in range(N):
            cone, p0, ln, r1 = beam_cone(lift, half, k * PITCH)
            for nm, s, col, grp, mat in P:
                if "_spin" in grp or "_tilt" in grp:
                    continue
                try:
                    v = s.intersect(sm._shape(cone)).Volume()
                except Exception:
                    v = -1
                if v > 1.0:
                    hit.append((k + 1, nm, round(v, 1)))
        print(f"light cone (half angle {half:g} deg) against frame, blocks, pulleys, belts, motors:", hit[:10] or "clear")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--up", choices=("y", "z"), default="y")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--lift", type=float, default=0.0, help="spacer thickness under the lens for the check and the previews")
    a = ap.parse_args()
    if a.check:
        run_check(a.lift)
        return
    report(a.lift)
    OUTD.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    export_all(a.up == "y")
    write_bom()
    wr.build()
    P = wr.all_parts(wr.poses_same_angle(3)) + build_set(a.lift)
    root = cq.Assembly(name="led_spot_holders")
    for nm, s, col, grp, _ in P:
        if "led" in grp or nm.startswith("r1_rail"):
            root.add(s.rotate((0, 0, 0), (1, 0, 0), -90) if a.up == "y" else s, name=nm, color=sm.cqc(col if col else "#cccccc"))
    root.save(str(OUTD / "led-spot-holder-assembly.step"))
    box_ = (-60, 760, 0, 150, -10, 170)
    sm.render(P, IMG / "overview.png", [(12, 64, "LED spot holders on the rail's front slot")], box_=(-60, 760, 0, 160, -10, 260), zoom=1.6, only=("r1_rail", "print_led", "print_lens", "placeholder_led", "placeholder_lens", "print_spindle_block", "r1u"))
    sm.render(P, IMG / "holder-closeup.png", [(22, 55, "Holder, collar, star and lens under unit 1"), (0, 180, "Side view from the right: beam towards the ring centre")],
              box_=(-45, 45, 50, 140, -5, 60), zoom=1.1, only=("r1_rail", "print_led_holder_1", "print_lens_collar_1", "placeholder_led_star_1", "placeholder_lens_1"))
    print("Wrote", OUTD / "led-spot-holder-assembly.step", "and previews in", IMG)


if __name__ == "__main__":
    main()
