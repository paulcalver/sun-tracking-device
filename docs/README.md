# Docs

Drafts unless a doc says otherwise. Each design's CAD script is in `cad/src/`; each doc names its own.

## Sun dials (current)
| Doc | What | Status |
|---|---|---|
| [`sun-dials/sun-dial-v1.md`](sun-dials/sun-dial-v1.md) | **Sun dial v1: build and wiring.** Printed discs, peak-indicator LEDs, power, cable, pin maps, test order. | build target |
| [`sun-dials/sun-dial-small.md`](sun-dials/sun-dial-small.md) | The smallest dial (100 mm discs, no slip ring, all printed), which v1 builds on. | base design |
| [`sun-dials/sun-dial-glow.md`](sun-dials/sun-dial-glow.md) | The small dial with discs lit from inside. | for later |
| [`sun-dials/sun-dial-one.md`](sun-dials/sun-dial-one.md) | 150 mm single dial with a slip ring and laser-cut frame. | earlier |
| [`sun-dials/gm2804-dials.md`](sun-dials/gm2804-dials.md) | Two dials on a wall plate, one for elevation and one for azimuth. | earlier |

Behaviour sketches: `../sim/sun-dials/` (open the .html files in a browser).

## Earlier concepts (`archive/`)
| Folder | What |
|---|---|
| [`archive/arm/`](archive/arm/) | The first idea, a sun-pointing robot arm: `HANDOVER.md` (decision log, 2026-11-01 to 03), simulation, feasibility, donor hardware, HDP30 harmonic drive, mechanism ideas. |
| [`archive/hinge-mirror/`](archive/hinge-mirror/) | Hinged mirror on a turning drum (v4): CAD brief, parts sourcing, single-joint test rig. |
| [`archive/wall-mirror/`](archive/wall-mirror/) | Wall-mounted tip-tilt mirror on two NEMA 11. |
| [`archive/line-mirrors/`](archive/line-mirrors/) | Line of seven wall mirrors: passive, wedge, wave and print-in-place wave versions. |
| [`archive/sun-pointer/`](archive/sun-pointer/) | Sun-pointer bead, with the interactive sun-ring concept page. |
| [`archive/finger-pointer/`](archive/finger-pointer/) | Tabletop pointing hand. |

[`references.md`](references.md): related work (Eliasson's *World illuminator* and others).
