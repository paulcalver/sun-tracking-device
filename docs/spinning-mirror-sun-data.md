# How sun data drives the mirrors: current state (for the project text)

Written 2026-12-01 from the committed code (`firmware/spinning_mirror_sun/`, commit a7da7f1 and the README at that point), `firmware/host/make_sun_cycle.py`, and the earlier design discussion. It supersedes the "host does the mapping" plan in `sun-data-control-handover.md`: the design moved on. Nothing here has run on hardware; the sketch compiles but the motion has not been seen or heard yet. Where something is design intent rather than something the code proves, it is marked **[intent]** and the owner should confirm the wording.

## In one paragraph
The piece does not track or reflect the sun. It reads the **sun's behaviour**: how fast the solar wind is blowing, how disturbed Earth's magnetic field is, how active the sun is across its 11-year cycle, and when it flares. That activity is turned into **how the mirrors spin**: calm sun gives a slow, varied tumble; a storm gives fast, nervous, one-directional spinning; a flare gives a sudden visible surge. Left alone, the piece plays back a whole solar cycle (December 2008 to December 2019, minimum to minimum) in about two hours, then loops.

## What the piece does when switched on (the default)
- Power-up: the drivers start by themselves about the autostart delay after power-up (`BOOT_IN_REPLAY 1`, soft start from zero). No laptop, no network, no feed lines needed.
- It plays **replay data set "cycle"** (`REPLAY_DATA_DEFAULT 1`): hourly NASA OMNI2 data for solar cycle 24, December 2008 to December 2019, stored in the firmware (`sun_cycle.h`, about 96,000 hourly samples). Quiet years at both ends, a stormy peak in the middle.
- Speed of the playback: 800 data minutes per real second, so the 11 years take about 2 hours and loop seamlessly. A data day passes in under 2 seconds. Adjustable with `rspeed`; `rseek <hours>` jumps; `rdata week` switches to last week's data.
- The device clock is the only time source. It is not synchronised to real time: the piece shows an invented, compressed history, not "the sun right now".

## From data to one number: "intensity" (0 to 1)
Each sample is turned into a single intensity, then smoothed (slewed at 0.25 per second) so hourly steps never jerk the motors.

| Data set | Intensity formula | Why |
|---|---|---|
| cycle (default) | 0.45 x Kp + 0.20 x solar wind speed + 0.35 x sunspot number | Kp (geomagnetic disturbance) is the most expressive and quickest-moving measure; wind speed adds a continuous underlay; the sunspot number carries the 11-year rise and fall, because wind and Kp alone peak in the **declining** phase (fast streams from coronal holes), not at sunspot maximum |
| week | 0.65 x Kp + 0.35 x wind speed | scaled to the week itself, so even a quiet week shows its small variations |

Each input is normalised on one fixed scale over the whole window (5th percentile = 0, median = about half, 95th = near full), so the minimum years genuinely play calm and the peak years rough, instead of every year being stretched to fill the range.

## From intensity to motion: two settings blended
The motion uses the firmware's `kick` jitter mode: the ring's speed jumps between a low and high end of a range at set intervals. Two presets were chosen by the owner by feel on the rig (the "owner's two favourite presets" in the code), and intensity blends smoothly from A to B:

| | A: calm sun (0) | B: storm or flare (1) |
|---|---|---|
| speed range | 35 to 125 rpm | 80 to 300 rpm |
| time between jumps | 0.5 s | 0.2 s |
| reversals | on (the ring changes direction at random) | off (one direction) |
| acceleration | 200 rad/s2 | 300 rad/s2 |

Reversals switch off between intensity 0.45 and 0.55, with a little hysteresis so it does not chatter at the crossover. So the character changes with the sun's mood: a calm sun gives slow, rambling, direction-changing tumbles; a disturbed sun gives fast, punchy, relentless one-way spinning.

**[intent]** Why kick presets rather than smooth drift: the wobble reads as natural, unpredictable motion of the mirrors and glints, and a disturbed sun should look more agitated, not just faster. The owner should add their own reason in the project text.

## Flares: visible surges
- A flare event pushes intensity to 0.80 (class C), 0.95 (M) or 1.0 (X) quickly (rise 2 per second), holds it for 4, 7 or 10 seconds, then lets it fall with a 3-second time constant. The mirrors visibly lurch toward preset B and relax.
- **What counts as a flare in the cycle data:** OMNI has no flare list, so a "flare" here is a **geomagnetic storm**: the hour Kp first reaches 5 (C), 7 (M) or 8.33 (X). Strictly these are storms on Earth, which the sun's flares and eruptions cause, not the flares themselves, and they arrive a day or two later. State this plainly in any text. The week data set does use real flare times from NOAA, but that week had only four C flares and no M or X.
- Decision recorded earlier: flares are meant to be a clearly visible event, not subtle.

## The other mode: sun mode with a host (still in the firmware)
A host script (`firmware/host/sun_feed.py`) can send live or historic values over serial, and the device maps them: wind to centre speed (40 to 200 rpm), storm to wobble size (0.10 to 0.60) and swell time (0.5 s to 0.15 s), flares to a surge (wobble to 0.6 or 0.8 for 4 to 10 s, then decay). This is the original design, which uses the smooth "ou" wobble. It is built and dry-run tested against a fake device, but live data fetching is a stub, the percentile tables are placeholders, and it is not what plays at power-up. Treat it as the route to real-time live data later.

## Safety, in whatever mode
- The hard speed cap `MAX_SPINDLE_RPM` 300 and the acceleration cap are enforced in the ramp and in the step-rate conversion, whatever the data says.
- **Replay uses the full 300 rpm** (preset B), not the 200 rpm working ceiling that sun mode keeps. That is deliberate. Replay's kick mode is bounded by the cap and the ramp only.
- Sun mode (with a host) has a watchdog: no feed for 2 minutes eases to a calm idle, 30 minutes stops and releases the drivers. Replay has no watchdog (it needs no host).
- Stop, estop, `mode manual` or moving the remote dial leaves replay; the dial does not bring it back, send `mode replay`.
- Runs 24 hours with no daylight gate.

## What the mirrors are NOT doing
- Not following the sun's position or brightness, and not using weather or cloud cover (an earlier idea, dropped in favour of space-weather data).
- Not driven by real-time data in the default mode.
- The two motors run in lock-step at one speed: no per-half patterns.

## Where the data comes from (cite in the text)
- NASA OMNI2 hourly data (NASA SPDF, public, no key): solar wind speed, Kp index, daily sunspot number, 1963 to present. Used for the cycle.
- NOAA Space Weather Prediction Center: minute-resolution wind, Kp and flare data for the last week, used for the "week" set (23 to 30 Nov 2026 in the current build).
- The Nasa Research repo's volatility study (1975 to 2016) ranked nine solar and Earth measures by day-to-day change. Bursty ones (flare counts, M/X flares) suit discrete triggers; smooth ones suit continuous control; ap, Dst and solar wind sit in between; total solar irradiance barely moves. This is why flares are triggers, storminess shapes the character, and TSI is not used. It is a ranking of historic daily data and an inference about mapping, not tested on hardware.

## Related, not sun-linked
`firmware/spinning_mirror_sun_led/` is a copy of the sun sketch with a PWM-dimmed LED strip on D8. Its header says the LED is not tied to sun or replay mode: it is set by a separate `led` command. The sculpture-lighting session owns that.

## Caveats to keep out of the text as claims
- Nothing has run on hardware, so descriptions of how it looks and sounds are intended behaviour.
- The flare surges in the cycle data are storm-derived (above).
- Flare detection improved over the decades, so some of the early record is instrument change, not the sun.
- The cycle's intensity weights (0.45, 0.20, 0.35) and the presets are tuning choices, still to be refined by eye and ear.

## To confirm with the owner or the firmware thread before it goes in the text
1. That the cycle replay is the intended default for the exhibited piece (as of commit a7da7f1 it is).
2. Their own reasons for the two presets and for 2 hours per cycle.
3. Whether live data (the host route) is still wanted, or the loop of a solar cycle replaces it.
4. Whether any mapping changed after a7da7f1; the mirror-firmware thread has the latest.
