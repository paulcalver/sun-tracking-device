# cad

```
src/      CadQuery and matplotlib scripts (run from the repo root, e.g. python3 cad/src/sun_dial_v1.py)
  assets/   finger tracing sources, iPower GM2804 + AS5048A vendor STEP
out/
  sun-dial/             sun-dial-v1/ (build target), sun-dial-glow/ (with glow, for later) and sun-dial-small/ (the base v1 and glow import); archive/ holds sun-dial-one (150 mm, slip ring) and gm2804-dials (two-dial plate)
  hinge-mirror/         assembly/ (hinge-mirror-assembly.step, open in Fusion), parts/ (one STEP per part: print/ for the P1S, laser/ for flat parts with DXF cut outlines and *_engrave.dxf locating pockets, purchase/ reference shapes), archive/ (v1 exposed, test rig)
  earlier-concepts/     finger-pointer, line-mirrors, sun-pointer, wall-mirror
media/    pictures and video, in subfolders:
              previews/     renders, one folder per model
              animations/   hinged-mirror sun-tracking videos (MP4) by mirror: square-mirror/, round-mirror/ (150 mm disc on clear panel), hole-mirror/ (20 mm hole, white table, shadows); gif-drafts/ older GIFs; line-wave-viewer.mp4
              earlier-concepts/   to-scale drawings of earlier layouts (goalpost, pedestal, disc head, v1 exposed hinge)
              test-rig/     test joint rig drawings
```
Needs `pip install cadquery matplotlib`. Docs index: `../docs/README.md`.

## Sun dials (current)

Sun dial v1 (2026-12-02, the build target): `python3 src/sun_dial_v1.py` (`--check` for clashes) writes `out/sun-dial/sun-dial-v1/`, `../bom/sun-dials/bom-sun-dial-v1.csv` and previews in `media/previews/sun-dial-v1/`: printed discs, no inner glow, 10-hole peak indicator per face with a carrier for SK6812-E LEDs; notes in `../docs/sun-dials/sun-dial-v1.md`.

Sun dial with light (2026-11-16): `python3 src/sun_dial_glow.py` (`--check` for clashes) builds on `sun_dial_small.py` and writes `out/sun-dial/sun-dial-glow/`, `../bom/sun-dials/bom-sun-dial-glow.csv` and previews in `media/previews/sun-dial-glow/`: opal discs, perimeter LED strip, pinhole peak-elevation arcs, ambient sensor; notes in `../docs/sun-dials/sun-dial-glow.md`, behaviour in `../sim/sun-dials/sun-dial-glow.html`.

Smallest dial (2026-11-16): `python3 src/sun_dial_small.py` writes `out/sun-dial/sun-dial-small/`, `../bom/sun-dials/bom-sun-dial-small.csv` and previews in `media/previews/sun-dial-small/`: 100 mm discs on one GM2804, 120 mm frame, 140 mm turning base, no slip ring; v1 and the glow version import it. Notes in `../docs/sun-dials/sun-dial-small.md`.

Earlier dials (2026-11-16, outputs in `out/sun-dial/archive/`): `src/sun_dial_one.py` (150 mm discs, slip ring, laser-cut frame; `../docs/sun-dials/sun-dial-one.md`) and `src/gm2804_dials.py` (two dials on a wall plate; `../docs/sun-dials/gm2804-dials.md`). Behaviour sketches: `../sim/sun-dials/`.

## Earlier concepts

Hinged mirror v4 (2026-11-03): `src/hinge_mirror.py` (model, STEP, DXF, previews, `--check`) writes `out/hinge-mirror/assembly/hinge-mirror-assembly.step`; `make_bom.py` makes its BOM, `animate.py` and `sun_day.py` the GIFs, `sun_seasons.py` the MP4s. Earlier layouts (goal post, pedestal, exposed-hinge v1, test rig) are kept for reference. Details: `../docs/archive/hinge-mirror/cad-brief.md`.

Wall mirror concept (2026-11-04): `src/wall_mirror_nema11.py` writes `out/earlier-concepts/wall-mirror/wall-mirror-nema11.step` and renders to `media/previews/wall-mirror/`; notes in `../docs/archive/wall-mirror/wall-mirror-nema11.md`.

Line of 7 wall mirrors, passive and wedge versions (2026-11-04): `src/line_mirrors.py` writes `out/earlier-concepts/line-mirrors/*.step` and renders to `media/previews/line-mirrors/`; `--check` runs clash and Sun-view ray checks; notes in `../docs/archive/line-mirrors/line-mirrors.md`.

Sun pointer bead (2026-11-12): `src/sun_pointer_bead.py` writes `out/earlier-concepts/sun-pointer/sun-pointer-bead.step` and renders to `media/previews/sun-pointer/`; `--check` tests the tip against the sun formulas and sweeps spin and tilt for clashes; notes in `../docs/archive/sun-pointer/sun-pointer-bead.md`; the interactive concept is `../docs/archive/sun-pointer/sun-ring-concept.html`.

Finger pointer (2026-11-13): `src/finger_pointer.py` writes `out/earlier-concepts/finger-pointer/` (assembly STEP, parts split laser/print/purchase with DXF and engraving PNGs) and `../bom/archive/finger-pointer/bom-finger-pointer.csv`, previews in `media/previews/finger-pointer/`; `src/trace_finger.py` traces the hand outline from `src/assets/finger-source.jpg`; `--check` runs interference tests; notes in `../docs/archive/finger-pointer/finger-pointer.md`.
