# Submission draft, v3 (2026-12-01): 1,000 words maximum, excluding references and captions

Square brackets mark things for you to check or fill in. Captions are kept short and don't count towards the limit. Every quotation needs checking against your own copy, with a page number added.

---

# [Title]

By Paul Calver

**Six mirrors turn in perfect step on a single clock, and tumble out of it, each in its own way.**

[Video demo link]

## Introduction

Laplace once imagined an intelligence that knew every particle in the universe and every force upon it, and so saw the future as plainly as the past.

Six round mirrors hang in rings along a rail. The rings turn together, exactly together, quickening and slowing as one. The mirrors inside them are free. Nothing drives them. They tip and roll on their hinges, fall into step for a moment, then drift away, as if following a wish of their own.

*Order, and what slips out of it.*

Two stepper motors turn every ring through belts and pulleys, keeping time not to a clock but to the sun's weather: eleven years of it, played back in two hours.

Every part of it obeys the same laws. As a mirror passes through the right angle, light reaches you as a single flash. Where you stand decides which flashes are yours, and the person beside you is watching a different piece. Watched for a while, the drift becomes something to settle into rather than solve. Whether it could ever be calculated, or whether a formula that holds everything is our wish rather than the world's, the work leaves open.

## Concept and Background Research

The work grew from two books read side by side: Stephen Hawking's *A Brief History of Time* (1988) and Neil Lawrence's *The Atomic Human* (2024). Both return to Laplace's demon (Laplace, 1814).

Hawking shows how this came undone. Heisenberg's uncertainty principle forbids measuring a particle's position and speed exactly at once, ending Laplace's dream of determinism (Hawking, 1988, p. [?]). Even with complete laws, we cannot solve Newton's equations exactly for three bodies (p. [?]). Hawking sets out three possibilities:

- a complete unified theory that we will one day find;
- "no ultimate theory of the universe, just an infinite sequence of theories that describe the universe more and more accurately" (p. [?]);
- no theory at all beyond a certain point, with events occurring at random.

The second and third interest me most: perhaps the single neat formula is a human wish rather than a property of the world.

Lawrence names the gap between the demon's knowledge and our own ignorance Laplace's gremlin (Lawrence, 2024, p. [?]).

The piece stages both. The rings are the demon: computed, repeatable, in lock-step. The mirrors are the gremlin: each receives identical input at the same instant, yet tiny differences in friction, mass and tolerance send each somewhere different. It is classical mechanics, deterministic in principle and unpredictable in practice. The sun sits between the two: we can compute its position years ahead, yet cannot reliably forecast its storms.

Perspective completes it. A mirror flashes at you only when its face sits halfway, in angle, between the light and your eye, so nobody sees the whole work. Olafur Eliasson's *Rainbow Assembly* (2016) works the same way: each visitor sees their own rainbow. Against the demon's view from nowhere, each of us sees from one place.

The work belongs to kinetic art of repeated simple mechanisms: in Zimoun's installations, identical elements produce variation none contains alone [work, year].

Alongside the physics sits a quieter aim that runs through my practice, including my ongoing *Sunlight Colour Study*: to slow down and notice natural variation that usually passes unseen. Kai Lab's *Sinusoidal Noise 3x9* [year] shares it, finding "the beauty in natural variation" and hoping for a life "more attuned to the rhythms of nature" [check wording]. Here those rhythms are the sun's eleven-year cycle, compressed until it can be watched, and mirrors that never quite agree.

[Fig. 1: concept sketch or simulator still. *Free-hinge concept: nothing drives the mirror.*]

## Technical Implementation

My mid-term proposal was a different piece: hanging light-and-sound units. I moved away from it to bring the project closer to my ongoing research into light, time and natural forces, keeping its central aim: differences that come from physical movement, not code.

A three.js simulator compared a free-hinged mirror in a spinning ring with geared and air-driven alternatives; the free hinge won because only there is the movement not prescribed. Early designs used small brushless motors; a 150 mm stepper test rig followed, as larger mirrors needed torque, and changes of speed, not top speed, made the flashes.

[Fig. 2: brushless concept render and 150 mm test rig. *From brushless concept to stepper test rig.*]

The final piece is six 100 mm mirrors on an 870 mm aluminium rail. A NEMA 17 at each end drives three rings through chained GT2 belt loops. This makes lock-step physical as well as digital. Each mirror, two acrylic discs on a printed carrier, swings on a free 4 mm axle in two small bearings. The hinge took the most iteration, a fraction of a millimetre at a time (Fig. 3).

[Fig. 3: hinge test prints. *Bearing pockets at 9.10, 9.14 and 9.25 mm. All parts modelled in CadQuery and printed in PLA on a Bambu Lab P1S.*]
[Fig. 4: belt chain and spindle blocks. *One motor, three rings, chained belts.*]
[Fig. 5: mirror carrier. *A hidden weight pad lets each mirror rest level, so the piece starts in order.*]

A Seeed XIAO ESP32-S3 drives two TMC2209 stepper drivers at 24 V. A 100 kHz timer sends both motors' step pulses in one register write, so they move on the same tick. The piece starts by itself at power-up.

[Fig. 6: wiring diagram and electronics tray. *Controller and drivers in a sliding tray under the rail.*]

The motion comes from NASA's OMNI2 hourly data for solar cycle 24, 2008 to 2019 (King and Papitashvili, 2005). Geomagnetic activity, solar wind speed and sunspot number combine into a single intensity. A calm sun gives slow, reversing jumps in speed and storms give fast, one-way spinning. These jumps make the mirrors tumble.

[Fig. 7: intensity over the replayed cycle. *Eleven years of space weather, minimum to minimum.*]

## Reflection and Future Development

The decisive step was to stop designing a drive for the mirrors and let them go free. I also learnt to simplify, from a motor per mirror, a wireless controller and dials to two motors, belts and no controls. Equally, any changing speed would make the mirrors tumble: the sun earns its place through meaning, not mechanical need. [Your own view: what did not go as hoped?]

Next, I would replace the lamp with sunlight, in a window or outdoors, so the sun both drives the motion and makes the flashes. I would also like the disorder to come directly from the universe: first through cosmic ray counts from the Neutron Monitor Database, which fall when an active sun shields Earth, and later a small muon detector, so particles passing through the room nudge the motors.

## References

[Harvard assumed; confirm the style. Add access dates.]

**Conceptual**

- Eliasson, O. (2016) *Rainbow assembly*. Available at: https://olafureliasson.net/artwork/rainbow-assembly-2016/ (Accessed: [date]).
- Hawking, S. (1988) *A Brief History of Time: From the Big Bang to Black Holes*. London: Bantam Press. [Edition you read]
- Kai Lab ([year]) *Sinusoidal Noise 3x9*. Available at: https://kailaboratory.com/sinusoidal-noise-3x9 (Accessed: [date]).
- Calver, P. (2026) *Sunlight Colour Study* [ongoing project]. Available at: [URL] (Accessed: [date]).
- Laplace, P.-S. (1814) *Essai philosophique sur les probabilités*. Paris: Courcier. Translated by F.W. Truscott and F.L. Emory (1902) as *A Philosophical Essay on Probabilities*. New York: Wiley.
- Lawrence, N.D. (2024) *The Atomic Human: Understanding Ourselves in the Age of AI*. London: Allen Lane. [Check the imprint]
- Zimoun ([year]) [work]. Available at: [URL] (Accessed: [date]).

**Technical and data**

- CadQuery contributors ([year]) *CadQuery*. Available at: https://github.com/CadQuery/cadquery (Accessed: [date]).
- Espressif Systems ([year]) *Arduino core for the ESP32*. Available at: https://github.com/espressif/arduino-esp32 (Accessed: [date]).
- King, J.H. and Papitashvili, N.E. (2005) 'Solar wind spatial scales in and comparisons of hourly Wind and ACE plasma and magnetic field data', *Journal of Geophysical Research*, 110(A2), A02104.
- NASA Space Physics Data Facility ([year]) *OMNIWeb: OMNI2 hourly data*. Available at: https://omniweb.gsfc.nasa.gov/ (Accessed: [date]).
- three.js authors ([year]) *three.js*. Available at: https://threejs.org/ (Accessed: [date]).

**Future development**

- Axani, S.N., Frankiewicz, K. and Conrad, J.M. (2018) 'The CosmicWatch Desktop Muon Detector: a self-contained, pocket sized particle detector', *Journal of Instrumentation*, 13, P03019. [Check]
- NMDB ([year]) *Real-time Database for high-resolution Neutron Monitor measurements*. Available at: https://nmdb.eu/ (Accessed: [date]).

**Use of AI tools**

[Check your institution's policy and adapt this.] The firmware, CAD scripts and data-processing scripts were developed with the AI coding assistant Claude Code (Anthropic). I directed it through conversation, made the design decisions, and tested and adjusted the results on the physical piece.

---

## Open checks

1. Quotations and page numbers against your copies; gremlin or goblin in Lawrence.
2. Title, video link, images.
3. The Zimoun work, the Kai Lab year.
4. Your own reflection sentence.
5. Citation style.
