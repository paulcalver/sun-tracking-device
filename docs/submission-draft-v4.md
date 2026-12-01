# Submission draft, v4 (2026-12-01): about 800 words, excluding references and captions

Square brackets mark things for you to check or fill in. Captions are kept short and don't count towards the limit. Every quotation needs checking against your own copy, with a page number added.

---

# Order + Noise

By Paul Calver

**Six mirrors turn in perfect step on a single clock, and tumble out of it, each in its own way.**

[Video demo link]

## Introduction

Laplace once imagined an intelligence that knew every particle in the universe and every force upon it, and so saw the future as plainly as the past.

Six round mirrors hang in rings along a rail. The rings turn together, exactly together. The mirrors inside them are free. Nothing drives them. They tip and roll, fall into step for a moment, then drift away, as if following a wish of their own.

*Order, and what slips out of it.*

Two stepper motors turn every ring through belts and pulleys, keeping time not to a clock but to the sun's weather: eleven years of it, played back in two hours.

Every part obeys the same laws. As a mirror passes through the right angle, light reaches you as a flash, and where you stand decides which flashes are yours. Watched for a while, the drift becomes something to settle into rather than solve. Whether it could ever be calculated, or whether a formula for everything is our wish rather than the world's, the work leaves open.

## Concept and Background Research

The work grew from reading Stephen Hawking's *A Brief History of Time* (1988) alongside Neil Lawrence's *The Atomic Human* (2024). Both return to Laplace's demon (Laplace, 1814). Hawking shows how it came undone. The uncertainty principle forbids knowing a particle's position and speed exactly at once (Hawking, 1988, p. [?]), and even with complete laws we cannot solve Newton's equations exactly for three bodies (p. [?]). He sets out three possibilities: a complete theory we will one day find; "no ultimate theory of the universe, just an infinite sequence of theories that describe the universe more and more accurately" (p. [?]); or no theory at all beyond a certain point. The last two suggest that a single neat formula may be a human wish rather than a property of the world. Lawrence names the gap between the demon's knowledge and our own ignorance Laplace's gremlin (Lawrence, 2024, p. [?]).

The piece stages both. The rings are the demon: computed and in lock-step. The mirrors are the gremlin. Each receives identical input, yet tiny differences in friction and mass send each somewhere different: deterministic in principle, unpredictable in practice. The sun sits between the two. Its position can be computed years ahead; its storms cannot.

A mirror flashes at you only when its angle is exactly right for your eye, so nobody sees the whole work. As in Olafur Eliasson's *Rainbow Assembly* (2016), each visitor sees their own.

Alongside the physics sits a quieter aim that runs through my practice, including my ongoing *Sunlight Colour Study*: to slow down and notice natural variation. Zimoun's installations, where identical elements produce variation none contains alone [work, year], share it. So does Kai Lab's *Sinusoidal Noise 3x9* [year], which seeks "the beauty in natural variation" [check wording]. Here the rhythm is the sun's eleven-year cycle, compressed until it can be watched.

[Fig. 1: concept sketch or simulator still. *Free-hinge concept: nothing drives the mirror.*]

## Technical Implementation

My mid-term proposal was a different piece: hanging light-and-sound units. I moved away from it towards my ongoing research into light, time and natural forces, keeping its aim: differences that come from physical movement, not code.

Small brushless motors gave way to a 150 mm stepper test rig, as larger mirrors needed torque, and changes of speed, not top speed, made the flashes.

[Fig. 2: brushless concept render and 150 mm test rig. *From brushless concept to stepper test rig.*]

The final piece is six 100 mm mirrors on an aluminium rail. A NEMA 17 at each end drives three rings through chained belts, making lock-step physical as well as digital. Each acrylic mirror swings on a free axle in two small bearings. The hinge took the most iteration, a fraction of a millimetre at a time (Fig. 3). A XIAO ESP32-S3 drives two TMC2209 stepper drivers from one 100 kHz timer, so both motors step on the same tick.

The form follows industrial, functional design with a minimalist eye: an aluminium rail, exposed belts and bearings, nothing added for decoration. Most parts are printed in carbon-fibre PLA for its deep matte black, which recedes so that only the mirrors and their light stand out. The brackets for the LED strip are carbon-fibre ASA, which tolerates the strip's heat. A 24 V LED strip along the rail lights the mirrors, its brightness set by the controller.

[Fig. 3: hinge test prints. *Bearing pockets at 9.10, 9.14 and 9.25 mm. All parts modelled in CadQuery and printed in PLA-CF and ASA-CF on a Bambu Lab P1S.*]
[Fig. 4: belt chain and spindle blocks. *One motor, three rings, chained belts.*]
[Fig. 5: mirror carrier. *A hidden weight pad lets each mirror rest level, so the piece starts in order.*]
[Fig. 6: wiring diagram and electronics tray. *Controller and drivers in a sliding tray under the rail.*]
[Fig. 7: detail of frame and mirror. *Matte PLA-CF against polished acrylic: the frame recedes, the mirrors catch the light.*]

The motion comes from NASA's OMNI2 hourly data for solar cycle 24, 2008 to 2019 (King and Papitashvili, 2005). A calm sun gives slow, reversing jumps in speed, and storms give fast, one-way spinning. These jumps make the mirrors tumble.

[Fig. 8: intensity over the replayed cycle. *Eleven years of space weather, minimum to minimum.*]

## Reflection and Future Development

I began wanting to make something that held control and freedom together, and it took a while to find out how. My first design was a simple device that pointed at the sun, an idea I will develop elsewhere. But I wanted something with more immediate energy, to play with the questions of control in Hawking and Lawrence. The free hinge was the answer: exact control of the rings, and none at all of the mirrors. [Confirm or replace: the first time you saw the mirrors drift apart.]

I also had to keep pulling myself back from complexity. The piece began with a motor per mirror, a wireless controller and dials, and at times I was adding data faster than meaning. It ended with two motors, belts, one data set and no controls, and it is better for it. [What did not go as hoped?]

If I make it again, I want it outside, or in a window, with sunlight in place of the LED strip, so the sun both drives the motion and makes the flashes. I would also let the disorder come from the universe itself: first cosmic ray counts from the Neutron Monitor Database, then a small muon detector, so particles passing through the room nudge the motors.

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
