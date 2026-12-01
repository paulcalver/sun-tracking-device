# Submission draft, v1 (2026-12-01)

Square brackets mark things for you to check, choose or fill in. The summary and Introduction are written in your Eliasson voice (they double as exhibition text). The other sections use a plain first-person academic register. Every quotation needs checking against your own copy, with a page number added.

---

# [Title: options below]

By Paul Calver

**Six mirrors turn in perfect step on a single clock, and tumble out of it, each in its own way.**

[Video demo link]

Title options, for discussion: *Out of Step*; *Lock-step*; *Demon and Gremlin*; *The Gremlin*; *Every Part Obeys*. "Laplace's Gremlin" is Neil Lawrence's phrase, so if it appears in the title it needs crediting.

## Introduction

In 1814 Pierre-Simon Laplace imagined an intelligence that knew the position of every particle in the universe and every force acting on it. For such a mind nothing would be uncertain: the whole future would lie open in front of it, as plainly as the past.

Six round mirrors hang in rings along a rail. The rings turn together, exactly together, quickening and slowing as one. The mirrors inside them are free. Nothing drives them. They tip and roll on their hinges, fall into step with one another for a moment, then drift away, as if following a wish of their own.

*Order, and what slips out of it.*

Two stepper motors, sharing one clock, turn all six rings through belts and pulleys. Eleven years of the sun's weather, played back in two hours, sets how they move: slow and wandering when the sun is calm, fast and restless when it storms.

Every part of it obeys the same laws. As a mirror passes through just the right angle, the light catches it and reaches you as a single flash. Where you stand decides which flashes are yours, and the person beside you is watching a different piece. Whether that drift could ever be calculated, or whether the wish for a formula that holds everything is ours rather than the world's, the work leaves open. It is offered as a place to sit with the question.

## Concept and Background Research

### The demon

The starting point was two books I read alongside each other: Stephen Hawking's *A Brief History of Time* (1988) and Neil Lawrence's *The Atomic Human* (2024). Both return to the same figure, Laplace's imagined intelligence, later called his demon, from the *Philosophical Essay on Probabilities* (Laplace, 1814). If you knew the exact state of everything at one moment, and the laws that govern it, you could compute everything that follows.

Hawking describes how the twentieth century undid this hope. Heisenberg's uncertainty principle means you can never measure a particle's position and speed exactly at the same time, which Hawking presents as the end of Laplace's dream of a fully deterministic model of the universe (Hawking, 1988, [ch. 4, p. ?]). He makes a second, more everyday point too. Even with a complete theory, we could not predict events in general: we cannot solve Newton's equations exactly for even three bodies, and the difficulty grows with every particle added (Hawking, 1988, [ch. 10/11, p. ?]). Knowing the laws is not the same as being able to compute their outcomes.

He also sets out three possibilities for the search itself. There may be a complete unified theory we will one day find. There may be "no ultimate theory of the universe, just an infinite sequence of theories that describe the universe more and more accurately" (Hawking, 1988, p. [?]) [check wording]. Or there may be no theory at all beyond a certain point, with events occurring at random. The second and third possibilities interest me most: that a single neat formula may be a human wish rather than a property of the world.

### The gremlin

Lawrence points out that Laplace himself did not stop at the demon. In the same essay he turns straight to our ignorance, and to probability as the tool for living with it. Lawrence names that gap, between what perfect computation promises and what we can actually know, Laplace's gremlin [check: gremlin or goblin in the book; page] (Lawrence, 2024). His wider argument concerns what is left that is distinctly human when machines compute far faster than we do. His answer is close to this: a single body, in one place, perceiving the world with limited information.

### The piece as demon and gremlin

The work stages these two halves in one mechanism.

- **The demon is the rings.** Two stepper motors run from one hardware timer, so every step pulse leaves on the same tick, and belts and pulleys link the rings physically. Their motion is computed, repeatable and predictable.
- **The gremlin is the mirrors.** Each mirror hangs on a free hinge that nothing drives. Every mirror receives the same input, at the same moment. Yet small differences in hinge friction, mass and print tolerance, amplified by a driven, free-swinging system, send each one somewhere different.

Nothing quantum or mysterious happens here. It is classical mechanics: deterministic in principle and unpredictable in practice. That is the point both authors make. The laws can be fully known while their outcomes stay beyond calculation.

### The sun as a middle term

The rings' speed is driven by recorded space weather. We can compute the sun's position to the second, years ahead, yet we still cannot reliably forecast its storms. The most studied object in the sky sits between the two halves of the piece: part ordered, part beyond prediction.

### Perspective

A mirror sends light to you only at the instant its face sits exactly halfway, in angle, between the light and your eye. So the sequence of flashes depends on where you stand, and nobody sees the whole work. Olafur Eliasson's *Rainbow Assembly* (2016) makes the same move. The rainbow exists only at a particular angle between light, water and viewer, so each visitor sees their own (Eliasson, 2016). Here it sets the demon's view from nowhere against the one place each of us can actually see from. In Lawrence's terms, that is the human remainder.

### Making tradition

The work sits within kinetic and light art built from repeated simple mechanisms. In Zimoun's installations, large numbers of identical motors and materials produce variation that no single element contains [specific work and year] (Zimoun, [year]). Kai Lab's *Sinusoidal Noise 3x9* arranges a grid of units moving through slow natural variation. The studio describes the aim as inviting people to "slow down, observe the gentle shifts" and to find "the beauty in natural variation" [check wording against the page] (Kai Lab, [year]). [Optional: László Moholy-Nagy's *Light-Space Modulator* (1930), a motorised machine of reflective surfaces throwing moving light around a room, is an early ancestor of this work.]

From Eliasson I have also taken a way of writing about the work. It speaks to you directly, discloses the mechanism once and plainly, and leaves its questions open rather than answering them.

[Concept sketches: the early gimbal concept page (sim/spinning-mirror/spinning-mirror-gimbal-concept.html), sketches of the ring and hinge]

## Technical Implementation

### Development path

The project began as a single circular mirror hinged inside a ring on a vertical shaft. I tested four ways to move the mirror in a three.js concept simulator: a motor on the ring, a fixed crown gear, air-driven plates, and a free hinge with a jittery motor. I chose the free hinge because it was the only option where the mirror's movement was not prescribed. That choice is the concept.

- **Brushless first.** The first CAD versions used a small brushless gimbal motor (iPower GM2804) for silence, with a 60 to 80 mm mirror, and a trio and a row of seven.
- **NEMA 17 test rig.** I moved to a 150 mm single rig on a NEMA 17 stepper. Larger mirrors needed more torque, the larger brushless motor was out of stock, and I found that changes of speed mattered more than top speed for producing flashes. A slight motor hum was an acceptable trade.
- **The wall piece.** The final piece is six 100 mm mirrors on one 870 mm aluminium extrusion rail. Instead of one motor per mirror, a NEMA 17 at each end drives three units through a chain of GT2 belt loops at 140 mm pitch. This halves the motor count, and it makes lock-step a physical fact as well as a digital one.

[Images: brushless concept render, 150 mm test rig, wall piece CAD render, finished piece]

### Mechanism

- **Spindle:** each ring sits on an 8 mm steel rod running in two 608ZZ bearings in a printed block, with a double pulley carrying the belt in and out.
- **Hinge:** the mirror carrier turns on a 4 mm axle in two 684ZZ bearings set into the ring. Nothing drives this axis.
- **Mirrors:** each mirror is two 1.5 mm acrylic discs glued to either face of a thin printed carrier, so the piece flashes from both sides. A small hidden weight pad on one edge makes the mirrors hang level at rest, so the piece starts in order before it falls out of it.
- **Materials:** all printed parts are matt PLA, printed on a Bambu Lab P1S. The motor brackets are carbon-filled PLA, for stiffness under the motor's weight and the belt tension.

The hinge was the part that mattered most and needed the most iteration. The bearing pockets were printed at several sizes. At 9.1 mm the bearing was squeezed and dragged, and at 9.25 mm it was loose; 9.14 mm gave the right fit. A relief behind each bearing stops the turning inner race rubbing on the plastic. The axle's exit hole was opened up, and the carrier hubs lengthened by 0.3 mm to take up end play. Each change was small, but together they decide whether a mirror tumbles freely or sticks.

The model is parametric, written in Python with CadQuery. The script generates every printed part, a full assembly, a bill of materials, and a clash check that sweeps the mirrors through random tumble positions.

[Images: test prints of the hinge and bearing pockets, belt chain, electronics tray]

### Electronics

- **Controller:** a Seeed XIAO ESP32-S3 drives two TMC2209 stepper drivers at 1/8 microstepping from a 24 V supply, with a buck converter supplying 5 V.
- **Enclosure:** everything sits in a printed sliding tray under the rail, which pulls forward for servicing.
- **Controls removed:** an earlier version had a wireless remote with physical dials. I dropped it so the piece runs entirely by itself.

[Image: wiring diagram, electronics/spinning-mirrors/wall-row-100/wiring.svg]

### Firmware: the demon's clock

The firmware runs a 100 kHz hardware timer interrupt with a phase accumulator per motor. When motors share a speed, their step pulses leave in a single register write on the same tick, so they are in exact lock-step. A 1 kHz loop ramps speed with a capped acceleration, keeping it inside the motors' torque budget. A hard cap of 300 rpm on the rings is enforced at every stage, since the energy in a spinning mirror grows with the square of its speed. A browser control page over Web Serial lets me tune and test it, but the finished piece needs no computer: it starts by itself at power-up.

### Data: the sun's weather

The motion is driven by NASA's OMNI2 hourly dataset (King and Papitashvili, 2005) for solar cycle 24, from December 2008 to December 2019, one minimum to the next. About 96,000 hourly samples are stored in the firmware and played back at 800 data minutes per second, so eleven years pass in about two hours and then loop.

Each hour is reduced to a single intensity between 0 and 1. It mixes three measures:

- **The Kp index of geomagnetic disturbance:** the quickest and most expressive of the three.
- **Solar wind speed:** a continuous underlay.
- **Sunspot number:** this carries the eleven-year rise and fall.

Each is normalised across the whole cycle, so the quiet years really play calm. Intensity blends between two motion presets that I chose by eye on the rig:

| | Calm sun | Storm |
|---|---|---|
| Ring speed | jumps between 35 and 125 rpm | jumps between 80 and 300 rpm |
| Time between jumps | 0.5 s | 0.2 s |
| Direction | reverses at random | one direction |

These sudden changes of speed are what make the mirrors tumble. Geomagnetic storms in the record trigger a visible surge towards the storm preset, which then relaxes. OMNI holds no flare list, so these surges mark storms arriving at Earth rather than the flares themselves. The timing of each jump is random, but every motor receives the same jump at the same moment. The divergence between the mirrors is physical, not programmed.

[Optional diagram: data to intensity to preset to rings to mirrors]

### Light

[Confirm the light source: a fixed lamp, and whether the LED strip on the rail is part of the exhibited piece.]

## Reflection and Future Development

[These are suggestions from the project history. Replace them with your own view.]

The most useful decision was to stop designing a drive for the mirrors and let them go free. Everything I learnt about the piece came from accepting that I could control the rings precisely and the mirrors not at all. Most of my time went into making that freedom possible: hinges with enough friction to sit level, and little enough to tumble. That was slow, physical, print-by-print work, and it taught me how much a tenth of a millimetre decides in a mechanism like this.

I also learnt to simplify. The piece started with one motor per mirror, a wireless controller and dials. It ended with two motors, belts and no controls at all, and it is better for it. The same was true of the data. Mechanically, any changing speed would make the mirrors tumble. The sun earns its place through what it means, not because the mechanism needs it.

[What did not go as hoped: noise, belt tension, flash visibility, setup time?]

**Future development**

- **Real sunlight.** The clearest next step is to replace the lamp with the sun itself: installing the piece in a window or outdoors, so the sun's weather drives the motion and the sun's own light makes the flashes.
- **The universe's noise.** I would like the disorder to come from a measurement of the universe itself. A first stage could add cosmic ray counts from the Neutron Monitor Database (NMDB), which run opposite to the sun. When the sun is active its magnetic field shields Earth from galactic cosmic rays and the counts fall, and at solar minimum they rise. In the replay, the sun and the wider universe would take turns. A later stage would build a small muon detector, such as the open-source CosmicWatch, so that particles passing through the room nudge the motors in real time.
- **Scale.** More mirrors, and the two halves of the rail running different patterns, would test how far order and disorder can be pushed apart.

## References

[Style: Harvard is assumed here; confirm the style your lecturer recommends. Add an access date to every URL.]

**Conceptual**

- Eliasson, O. (2016) *Rainbow assembly*. Available at: https://olafureliasson.net/artwork/rainbow-assembly-2016/ (Accessed: [date]).
- Hawking, S. (1988) *A Brief History of Time: From the Big Bang to Black Holes*. London: Bantam Press. [Edition you read]
- Kai Lab ([year]) *Sinusoidal Noise 3x9*. Available at: https://kailaboratory.com/sinusoidal-noise-3x9 (Accessed: [date]).
- Laplace, P.-S. (1814) *Essai philosophique sur les probabilités*. Paris: Courcier. English translation: Truscott, F.W. and Emory, F.L. (1902) *A Philosophical Essay on Probabilities*. New York: Wiley.
- Lawrence, N.D. (2024) *The Atomic Human: Understanding Ourselves in the Age of AI*. London: Allen Lane. [Check the imprint on your copy]
- [Optional] Moholy-Nagy, L. (1930) *Light-Space Modulator*. Harvard Art Museums / Busch-Reisinger Museum.
- Zimoun ([year]) [work]. Available at: [URL] (Accessed: [date]).

**Technical and data**

- CadQuery contributors ([year]) *CadQuery*. Available at: https://github.com/CadQuery/cadquery (Accessed: [date]).
- Espressif Systems ([year]) *Arduino core for the ESP32*. Available at: https://github.com/espressif/arduino-esp32 (Accessed: [date]).
- King, J.H. and Papitashvili, N.E. (2005) 'Solar wind spatial scales in and comparisons of hourly Wind and ACE plasma and magnetic field data', *Journal of Geophysical Research*, 110(A2), A02104.
- NASA Space Physics Data Facility ([year]) *OMNIWeb: OMNI2 hourly data*. Available at: https://omniweb.gsfc.nasa.gov/ (Accessed: [date]).
- three.js authors ([year]) *three.js*. Available at: https://threejs.org/ (Accessed: [date]). [Used in the concept simulator]
- Trinamic / Analog Devices ([year]) *TMC2209 datasheet*. [If you relied on it]

**Future development**

- Axani, S.N., Frankiewicz, K. and Conrad, J.M. (2018) 'The CosmicWatch Desktop Muon Detector: a self-contained, pocket sized particle detector', *Journal of Instrumentation*, 13, P03019. [Check before citing]
- NMDB ([year]) *Real-time Database for high-resolution Neutron Monitor measurements*. Available at: https://nmdb.eu/ (Accessed: [date]).

**Use of AI tools**

[Check your institution's policy and adapt this.] The firmware, the CAD scripts and the data-processing scripts were developed with the AI coding assistant Claude Code (Anthropic). I directed it through conversation, set the design decisions, and tested and adjusted the results on the physical piece.

---

## Open checks before this goes in

1. Every quotation and page number against your own copies (Hawking, Lawrence, Kai Lab).
2. Whether Lawrence's book says "gremlin" or "goblin".
3. Title.
4. Light source in the exhibited piece, and the LED strip.
5. The Zimoun work to cite.
6. Your own reflection: replace the suggested text.
7. Image list and the video link.
8. Citation style.
9. Small code note, not for the text: `ENABLE_REMOTE_DIAL` is still 1 in `spinning_mirror_sun.ino`, though the dials are dropped.
