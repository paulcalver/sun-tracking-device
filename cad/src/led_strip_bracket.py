#!/usr/bin/env python3
"""Bracket for a continuous LED strip bar in front of the 100 mm six-mirror wall piece (CadQuery). Draft: the aluminium LED channel has not been
ordered, so its cross-section is a set of named constants (marked MEASURE) at the top.

One 24 V warm-white COB strip fills the full 870 mm rail width (X = -85 to 785) in a black aluminium surface-mount LED channel (17 x 8 mm, opal
diffuser cover; profile drawing: 12 mm inner width, small clip grooves low on the outer sides). Printed ASA-CF brackets hold it out in front of the
mirrors: three standard brackets in the middle (STD_X) and an end bracket at each end of the same size, mirror images of each other. The lead end is at
X = 785 (the LEFT end as you face the piece; the front view in the main model runs X right to left), the plain end at X = -85.
Each bracket reuses the spot holder's clamp: a back plate on an M5 slide-in T-nut and an M5 x 8 screw in the rail's FRONT (viewer-side) slot, and an arm 58 mm forward (room for an L-key at the screw). The arm ends in a U pocket, tilted 63 degrees up at the ring centre, that the
channel slides into along the rail from the plain end; two small lips over the channel's top corners hold it in the pocket (no screws, no ties). The lead end has two small stop
tabs in the pocket corners that the channel butts against. The strip's 150 mm lead leaves the channel end between the tabs and lies in an open groove cut into
the outer face of that bracket (down the body, back along the arm and plate); a cable tie round the arm holds it. It leaves in free air past the plate's back face,
hangs round the end of the rail (about 20 mm across) and enters the REAR (wall-side) T-slot at its open end, alongside the motor cables. That needs the back
slot free: true for the desk variant (motor leads there); in the wall variant the standoff T-nuts fill it. The air span and the slot entry are not modelled.
PRINTING: plate, arm and body are all as wide as each other, so every bracket is one profile extruded along x and prints lying on its side on its inner end
face (the print_ready files are turned that way). The pocket, lips, tilt and arm are in-plane, the lead groove is an open recess in the top face (the last
layers), and the screw holes have 45 degree roofs pointing up the build. The only overhangs are the two 3 mm stop tabs. A snap-on cover (lead_cover, printed plate-down) hides the lead groove on the lead end bracket: a plate on the outer face and two
spring flanges that straddle the arm and hook over its inner end, 45 degree ramps both ways, so it presses on and pulls off by hand; it prints with the
plate flat on the bed and the flanges standing up. The spot holder (led_spot_holder.py)
is kept as it was.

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
PLAIN_S = -60.0                                    # screw centre of the plain end bracket at the rail's X = -85 end (the viewer's right)
LEAD_S = 2 * 350.0 - PLAIN_S                        # screw centre of the lead end bracket at the X = 785 end (the viewer's left): the plain one mirrored about the middle of the rail (X = 350), so the two ends match
BRACKET_X = (PLAIN_S,) + STD_X + (LEAD_S,)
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
KEY_RIB_W, KEY_RIB_H = 5.8, 1.6        # two key blocks in the 6.2 mm slot opening, one either side of the screw (the single 14 mm rib round the screw stopped the bracket seating)
KEY_X0, KEY_X1, KEY_CH = 6.5, 12.0, 0.4   # each block spans 6.5 to 12 mm from the screw centre (the 10 mm wide M5 T-nut covers 5 mm either side of the screw, plus 1.5 mm clear), tip edges chamfered
ARM_L, ARM_T = 58.0, 6.0     # arm reach 58 mm: the body starts about 44 mm in front of the screw head, room for a 4 mm L-key (short leg 25 mm) to turn the M5 screw
BK_W = 24.0                     # bracket body length along the rail (the pocket runs through it)
WALL = 2.0                      # pocket side wall
BODY_EXTRA = 3.6                # body beyond the pocket walls on each side
LIP_OVER, LIP_T = 0.8, 0.4      # retaining lip: overhang over the channel's top corners, and the vertical flat before its 45 degree underside
LIP_GAP = 0.2                   # lip underside clear of the channel top
LED_Z0 = 22.0                   # height of the pocket floor centre above the rail bottom (the pocket body then clears the L-key's path at the screw, Z = 10)
TILT_DEG = 63.0                 # pocket floor angle up from horizontal; 63 aims the beam at the ring centre from the 58 mm arm (the earlier 38 mm arm needed 71; the brief said about 75)
# bespoke end brackets (all x are local, the screw centre = 0): plate, arm and body all span the same x, so every bracket is one extruded profile and prints lying on its side
STOP_T, TAB_W = 3.0, 3.0                                           # lead end: two small stop tabs (3 mm deep along x, 3 mm wide) in the pocket corners instead of an end wall, so the end prints without a roof over the pocket
E_X1 = 12.0                                                       # inner end of the end brackets (the standard brackets span -12 to 12)
CH_END = -25.0                                                    # local x of the channel's left end (= global X -85) and of the end stop's inner face (the stop wall is 7 mm thick)
E_X0 = CH_END - STOP_T                                            # outer face of the end brackets (x = -28); the lead end keeps the tabs in the 3 mm between this and the channel end
LEAD_Z = 1.4                                                      # height of the strip's lead above the pocket floor (strip on the channel floor)
GRV_W, GRV_D, GRV_Z = 3.0, 2.5, 3.0                                # open groove in the outer face for the lead: width, depth, and height along the arm (arm is 6 mm thick)
# snap-on cover for the lead groove (print_strip_bracket_lead_cover): a thin plate over the outer face of the lead end bracket and two spring flanges that straddle the arm
CV_T, CV_FL_T, CV_GAP = 1.6, 1.6, 0.2                              # cover plate thickness, flange thickness, clearance between the flanges and the arm faces
CV_HOOK_H = 0.8                                                    # hook height (the flanges spring 0.6 mm to pass the arm's top and bottom faces); both hook faces are 45 degrees: it clips on and pulls off by hand
CV_Y0, CV_Y1 = 6.0, 10.0                                           # flange starts this far in front of the bracket plate's back face and stops this far short of the arm end (the body starts about 8 mm short of it)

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


def tear_x(r, y0, y1, z, sign=-1):
    """Hole along Y with a 45 degree roof pointing along sign * X: the brackets print lying on their side, so the roof points up the build."""
    c = cyly(r, y0, y1, 0, z)
    k = r * math.sqrt(0.5)
    tri = cq.Workplane("XZ", origin=(0, y1, 0)).polyline([(sign * k, z + k), (sign * k, z - k), (sign * r * math.sqrt(2), z)]).close().extrude(y1 - y0)
    return c.union(tri)


def key_blocks():
    out = None
    for sx in (-1, 1):
        x0, x1 = sorted((sx * KEY_X0, sx * KEY_X1))
        blk = box(x0, x1, Y_F - KEY_RIB_H, Y_F, SLOT_Z - KEY_RIB_W / 2, SLOT_Z + KEY_RIB_W / 2).faces("<Y").chamfer(KEY_CH)
        out = blk if out is None else out.union(blk)
    return out


def bracket():
    plate = box(-PL_W / 2, PL_W / 2, Y_F, Y_F + PL_T, 0, PL_H)
    arm = box(-BK_W / 2, BK_W / 2, Y_F + PL_T - 1.0, YC, 0, ARM_T)      # as wide as the plate and body: one extruded profile
    body = tilt(box(-BK_W / 2, BK_W / 2, -BY, BY, -60.0, WALL_H)).intersect(box(-BK_W, BK_W, Y_F, YC + 60, 0, 80))
    b = plate.union(arm).union(body)
    b = b.cut(tilt(box(-BK_W, BK_W, -PW, PW, 0.0, WALL_H + 1.0)))                          # U pocket, open at both ends
    for sy in (-1, 1):                                                                      # retaining lips: flat top, 45 degree underside so they print
        zt, yw = WALL_H, PW
        pts = [(sy * yw, zt), (sy * (yw - LIP_OVER), zt), (sy * (yw - LIP_OVER), zt - LIP_T), (sy * yw, zt - LIP_T - LIP_OVER)]
        lip = cq.Workplane("YZ", origin=(-BK_W / 2, 0, 0)).polyline(pts).close().extrude(BK_W)
        b = b.union(tilt(lip))
    # clamp, as the spot holder: key blocks in the slot opening either side of the screw, M5 through the plate with a recessed head
    b = b.union(key_blocks())
    b = b.cut(tear_x(SCREW_D / 2, Y_F - KEY_RIB_H - 1, Y_F + PL_T + 1, SLOT_Z))
    b = b.cut(tear_x(SCREW_CB_D / 2, Y_F + PL_T - SCREW_CB_DEPTH, Y_F + PL_T + 1, SLOT_Z))
    return b


def end_bracket(lead):
    """End bracket, drawn with its outer end at -x (the plain one at the rail's X = -85 end is used as is; the lead one at X = 785 is its mirror image).
    Plate, arm and body span the same x (one extruded profile, so it prints lying on its side). The pocket runs through the outer end; lead=True adds two
    small stop tabs there (the channel butts against them) and an open groove in the outer face for the strip lead, which passes out between the tabs."""
    plate = box(E_X0, E_X1, Y_F, Y_F + PL_T, 0, PL_H)
    arm = box(E_X0, E_X1, Y_F + PL_T - 1.0, YC, 0, ARM_T)
    body = tilt(box(E_X0, E_X1, -BY, BY, -60.0, WALL_H)).intersect(box(-60, 60, Y_F, YC + 60, 0, 80))
    b = plate.union(arm).union(body)
    b = b.cut(tilt(box(E_X0 - 1.0, E_X1 + 1.0, -PW, PW, 0.0, WALL_H + 1.0)))              # U pocket through the outer end and the open inner side
    for sy in (-1, 1):
        zt, yw = WALL_H, PW
        pts = [(sy * yw, zt), (sy * (yw - LIP_OVER), zt), (sy * (yw - LIP_OVER), zt - LIP_T), (sy * yw, zt - LIP_T - LIP_OVER)]
        b = b.union(tilt(cq.Workplane("YZ", origin=(E_X0, 0, 0)).polyline(pts).close().extrude(E_X1 - E_X0)))
    b = b.union(key_blocks())
    b = b.cut(tear_x(SCREW_D / 2, Y_F - KEY_RIB_H - 1, Y_F + PL_T + 1, SLOT_Z))
    b = b.cut(tear_x(SCREW_CB_D / 2, Y_F + PL_T - SCREW_CB_DEPTH, Y_F + PL_T + 1, SLOT_Z))
    if lead:
        for sy in (-1, 1):                                                                  # stop tabs in the pocket corners at the channel end
            y0, y1 = (PW - TAB_W, PW) if sy > 0 else (-PW, -(PW - TAB_W))
            b = b.union(tilt(box(E_X0, CH_END, y0, y1, 0.0, WALL_H - 0.5)))
        # the lead leaves the channel end between the tabs and lies in an open groove cut into the outer face (the top of the print): down the body, back along the arm and plate
        t = math.radians(TILT_DEG)
        yh, zh = YC - LEAD_Z * math.cos(t), ZC0 + LEAD_Z * math.sin(t)
        b = b.cut(box(E_X0 - 1.0, E_X0 + GRV_D, yh - GRV_W / 2, yh + GRV_W / 2, GRV_Z - GRV_W / 2, zh + 0.5))
        b = b.cut(box(E_X0 - 1.0, E_X0 + GRV_D, Y_F - 1.0, yh + GRV_W / 2, GRV_Z - GRV_W / 2, GRV_Z + GRV_W / 2))
    return b


def lead_cover():
    """Snap-on cover for the lead groove, drawn in the end bracket's local frame (outer face at x = -28, inner end at x = 12), like end_bracket().
    A plate over the outer face of the arm and body (the body's outline with the pocket opening filled in; it starts just past the clamp plate) hides the groove;
    two flanges straddle the arm and hook over its inner end face (45 degree ramps both sides, so it presses on and pulls off by hand). It prints with the
    plate flat on the bed and the flanges standing up the build: the hooks are 45 degree ramps and nothing else overhangs."""
    z0, z1 = -CV_GAP - CV_FL_T, ARM_T + CV_GAP + CV_FL_T            # the band spans the flanges' outer faces
    ya_f, yb_f = Y_F + CV_Y0, YC - CV_Y1                            # flange extent along Y
    xo = E_X0 - CV_T
    # the plate copies the bracket's end: the body's outline with the pocket opening filled in, and the arm; it starts just past the clamp plate
    body = tilt(box(xo, E_X0, -BY, BY, -60.0, WALL_H)).intersect(box(xo - 1.0, E_X0 + 1.0, Y_F, YC + 60.0, 0.0, 80.0))
    c = cq.Workplane("YZ", origin=(xo, 0, 0)).polyline([(ya_f, 0.0), (ya_f, z0), (yb_f + 2.0, z0), (yb_f + 2.0, z1), (ya_f, z1)]).close().extrude(CV_T).union(body)
    # no gaps: the same plate thickness continues under the body's leaning rear face, its lower edge a straight diagonal from the band's lower corner to the body's front bottom corner, and up the body's front face
    ph = math.radians(PHI)
    fy = lambda zz: YC + BY * math.cos(ph) - ((zz - ZC0 - BY * math.sin(ph)) / math.cos(ph)) * math.sin(ph)           # front face Y at world height zz
    c = c.union(cq.Workplane("YZ", origin=(xo, 0, 0)).polyline([(yb_f + 1.0, z0), (fy(0.0), 0.0), (fy(ARM_T), ARM_T), (yb_f + 1.0, ARM_T)]).close().extrude(CV_T))
    xt = E_X1 + 1.5                                                 # flange tip, past the arm end
    h = CV_HOOK_H
    g = ARM_T + CV_GAP                                              # inner face of the top flange
    top = [(E_X0 - CV_T, g), (E_X1 - 0.1, g), (E_X1 + 0.7, g - h), (xt, g), (xt, g + CV_FL_T), (E_X0 - CV_T, g + CV_FL_T)]
    bot = [(x, ARM_T - z) for x, z in top]
    for pts in (top, bot):
        c = c.union(cq.Workplane("XZ", origin=(0, yb_f, 0)).polyline(pts).close().extrude(yb_f - ya_f))
    return c


def lead_cover_world():
    return lead_cover().mirror("YZ")


def bracket_plain():
    return end_bracket(False)


def bracket_lead():
    return end_bracket(True).mirror("YZ")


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
    parts.append(("print_strip_bracket_end_plain", sm._shape(bracket_plain().translate((PLAIN_S, 0, 0))), PRINT_C, "led", "print"))
    parts.append(("print_strip_bracket_end_lead", sm._shape(bracket_lead().translate((LEAD_S, 0, 0))), PRINT_C, "led", "print"))
    for x in STD_X:
        parts.append((f"print_strip_bracket_{int(x)}", sm._shape(bracket().translate((x, 0, 0))), PRINT_C, "led", "print"))
    parts.append(("print_strip_bracket_lead_cover", sm._shape(lead_cover_world().translate((LEAD_S, 0, 0))), "#6fa8dc", "led", "print"))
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


def print_oriented(s, up_x=-1):
    """Lie the bracket on its side: every feature is an extrusion along x, so the bed face is a side face. up_x is the build direction along x:
    -1 (standard and right brackets): bed on the x-max face; +1 (left bracket): bed on its outer face (x = -32), so the end stop wall prints first and the pocket opens above it, with no roof."""
    s = s.rotate((0, 0, 0), (0, 1, 0), 90.0 if up_x < 0 else -90.0)
    bb = s.BoundingBox()
    return s.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def export_all(yup):
    for sub in ("print", "print_ready", "purchase"):
        d = PARTS / sub
        d.mkdir(parents=True, exist_ok=True)
        for old in list(d.glob("*.step")):
            old.unlink()

    def put(nm, s, ready=None, up_x=-1):
        proc = "print" if nm.startswith("print_") else "purchase"
        sh = s.rotate((0, 0, 0), (1, 0, 0), -90) if yup else s
        u.write_step(nm, sh, PARTS / proc / f"{nm}.step")
        if proc == "print":
            u.write_step(nm, print_oriented(ready if ready is not None else s, up_x), PARTS / "print_ready" / f"{nm}.step")
    put("print_strip_bracket", sm._shape(bracket()))
    put("print_strip_bracket_end_plain", sm._shape(bracket_plain()))
    put("print_strip_bracket_end_lead", sm._shape(bracket_lead()), None, 1)
    cov = sm._shape(lead_cover_world())
    sh = cov.rotate((0, 0, 0), (1, 0, 0), -90) if yup else cov
    u.write_step("print_strip_bracket_lead_cover", sh, PARTS / "print" / "print_strip_bracket_lead_cover.step")
    rd = cov.rotate((0, 0, 0), (0, 1, 0), 90.0)                                               # plate flat on the bed (outer face down), flanges standing up the build
    bb = rd.BoundingBox()
    u.write_step("print_strip_bracket_lead_cover", rd.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin)), PARTS / "print_ready" / "print_strip_bracket_lead_cover.step")
    ch, top = channel_ph()
    put("placeholder_led_channel", sm._shape(ch))
    put("placeholder_cob_strip", sm._shape(strip_ph(top)))
    print("Wrote part STEP files to", PARTS)


def write_bom():
    BOMF.parent.mkdir(parents=True, exist_ok=True)
    k = len(BRACKET_X)
    rows = [("process", "item", "qty", "note"),
            ("print", "Strip bracket, standard, ASA-CF, printed lying on its side (side face on the bed, no supports; the print_ready file is already turned)", len(STD_X), "middle supports at X = 175, 350, 525; the channel slides through the U pockets"),
            ("print", "Strip bracket, plain end at X = -85 (the viewer's right), ASA-CF, printed lying on its side", 1, "same size as the lead end; the channel slides in through it; plate X = -88 to -48"),
            ("print", "Strip bracket, lead end at X = 785 (the viewer's left), ASA-CF, printed lying on its side with the groove face up", 1, "mirror image of the plain end plus two stop tabs and an open lead groove in the outer face (cable-tie the wires); the lead goes round the rail end into the rear slot"),
            ("print", "Lead groove cover, ASA-CF or PETG, snaps over the lead end bracket (X = 785 end) and hides the strip lead; print with the plate flat on the bed and the flanges standing up (the print_ready file is already turned), no supports", 1, "plate over the outer face plus two 1.6 mm spring flanges that hook over the arm's inner end: press on, pull off by hand; a 0.2 mm clearance each side of the arm"),
            ("buy", "Black aluminium surface-mount LED profile with opal diffuser cover, 17 x 8 mm outside, 1 m", 1, "cut to 870 mm (X = -85 to 785); measure the real inner width and lips and set CH_WALL etc. in led_strip_bracket.py"),
            ("buy", "24 V warm white 3000 K COB LED strip, 8 mm wide, 528 LEDs/m, 1 m with a 150 mm lead", 1, "cut to about 860 mm (X = -80 to 780) and stuck in the channel; the 150 mm lead leaves at the X = -85 end and is laid in an open groove in the left bracket"),
            ("buy", "M5 slide-in T-nut for 2020", k, "front slot"),
            ("buy", "M5 x 8 socket cap screw", k, "head sits in the 10 mm counterbore")]
    with open(BOMF, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print("Wrote", BOMF)


def run_check():
    report()
    print("printed parts are single solids (standard, plain end, lead end):", len(sm._shape(bracket()).Solids()) == 1, len(sm._shape(bracket_plain()).Solids()) == 1, len(sm._shape(bracket_lead()).Solids()) == 1)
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
    for X, nm in ((STD_X[1], "middle bracket"), (PLAIN_S, "plain end bracket (X = -60)"), (LEAD_S, "lead end bracket (X = 760)")):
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
    sm.render(P, IMG / "bracket-closeup.png", [(24, 35, "Lead end bracket at X = 760, the left end as you face the piece"), (0, 180, "Side view: pocket tilted at the ring centre")],
              box_=(690, 800, 50, 150, -5, 60), zoom=1.1, only=("r1_rail", "print_strip_bracket_end_lead", "print_strip_bracket_lead_cover", "placeholder_led", "placeholder_cob"))
    # full assembly: the wall-mounted six-mirror piece (standoffs, rail, six units, belts, two motors, electronics box) plus the LED strip bar
    full = cq.Assembly(name="wall_row_100_with_led_strip")
    subs = {}
    for nm, sh, col, grp, _ in P:
        subs.setdefault(grp, cq.Assembly(name=grp)).add(sh.rotate((0, 0, 0), (1, 0, 0), -90) if a.up == "y" else sh, name=nm, color=sm.cqc(col if col else "#cccccc"))
    for g in subs.values():
        full.add(g)
    full.save(str(OUTD / "wall-row-100-with-led-strip-full-assembly.step"))
    fb = (-190, 830, 0, 170, -50, 270)
    sm.render(P, IMG / "full-assembly-front.png", [(0, 90, "Full assembly from the room, with the LED strip bar (X runs right to left)")], box_=fb, zoom=1.0)
    sm.render(P, IMG / "full-assembly-3q.png", [(16, 52, "Full assembly, three-quarter view from the room")], box_=fb, zoom=1.0)
    sm.render(P, IMG / "full-assembly-side.png", [(0, 0, "Full assembly, end view: wall left, strip bar right")], box_=(-20, 200, -10, 170, -50, 270), zoom=1.0)
    print("Wrote", OUTD / "led-strip-bracket-assembly.step", "and previews in", IMG)


if __name__ == "__main__":
    main()
