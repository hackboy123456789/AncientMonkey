# Could a Turtle Become an Ankylosaurus? 🐢 — script for review (round 2)

Stand-alone Short that loops. Same format as the approved duck and goat Shorts. 185 words, voiced and measured: 59.25 s.
Frame-1 hook text: TURTLE TO ANKYLOSAURUS?
Running gag: he only wants a nap. Loop: last line "So he finds a nice, quiet cave, because..." -> first line "This turtle just wants a nap. Nice cave!" (and the cave is T. rex's mouth again).
Why viewers stay: (1) a twist at 0:04 (the cave breathes), (2) a promise at 0:10 ("T. rex only gets three tries. On try three, something breaks. And it's not the turtle."),
(3) an on-screen counter TRY 1/3, 2/3, 3/3 that must be finished, (4) one second of silence after "Try three", (5) a second danger at 0:53 (the neighbor), (6) the loop.
The problem chain: bitten -> armor -> still fits in a mouth -> size -> soft belly -> width -> can't hit back -> hammer.

1. `t1_cave` 0:00.0-0:05.6: This turtle just wants a nap. Nice cave! Warm. Wet. Breathing.
   - visual: frame 1: tiny sleepy turtle in a blue nightcap, with a pillow, walks into a dark cave with big white pointed "rocks" in front and above, already large in frame. He fluffs the pillow, lies down on a soft red floor. Drip on "Wet". On "Breathing" the whole cave moves, his eyes open wide, and the camera pulls out: he is lying on the tongue of a T. rex. Light: warm red inside, cold blue outside. SFX: yawn, pillow puff, drip, deep breath, music stops. Badge: none (hook text only).
2. `t2_tries` 0:05.6-0:14.8: T. rex can bite through bone. And a turtle's shell is bone. His own ribs! But T. rex only gets three tries. On try three, something breaks. And it's not the turtle.
   - visual: jaws snap, he shoots out like a bar of soap and lands on his back, spinning. Quick X-ray: the shell is joined to his backbone and ribs. He looks at the X-ray and is shocked. T. rex holds up its two tiny fingers and tries to show three. Light: bright noon. SFX: snap, pop, plates spinning, X-ray buzz, crack on "breaks". Badges: SHELL = RIBS + BACKBONE, then TRIES 0/3.
3. `t3_plates` 0:14.8-0:20.7: Try one. So his skin grows bone, too! Even his eyelids! Now he's a garage that blinks.
   - visual: big bite, a loud clang, one T. rex tooth wobbles. Bone plates pop out in rows from his skin like popcorn. Close on his face: bone eyelids drop like two garage doors, one gets stuck halfway. Light: golden morning. SFX: clang, pops with rising pitch, garage motor, clunk. Badge: TRY 1/3, then BONE EYELIDS.
4. `t4_grow` 0:20.7-0:27.2: But he still fits in a mouth. So he grows! Heavy as an elephant! And as tall as a fridge. Now he's a speed bump.
   - visual: T. rex measures him against its mouth like a sandwich. Growth pumps: he gets longer and heavier, the ground cracks, but he never gets taller; a fridge-high ruler. T. rex walks past, not looking, trips over him and flies out of frame. Light: warm late sun. SFX: pumps, ground crack, ding, trip, long whistle, far crash. Badge: ABOUT 6 TONS.
5. `t5_belly` 0:27.2-0:36.6: Try two. T. rex goes for the soft belly. So he gets wide. Really wide! Scientists literally named him Great Belly. Now he's a pancake nobody can flip.
   - visual: T. rex pushes its snout under him to turn him over. He puffs out to the sides with each word until he fills the frame from left to right. Offended look on "Great Belly". T. rex uses a log as a spatula; the log bends and breaks and throws T. rex backwards. Light: pink sunset. SFX: strain, two inflate pumps, offended huff, wood creak, snap, boing. Badges: TRY 2/3, then MAGNIVENTRIS = GREAT BELLY.
6. `t6_hammer` 0:36.6-0:44.1: But all that armor, and he can't hit back. So his tail bones lock into a handle! And on the end, grows a hammer! Now he's a hammer that needs a nap.
   - visual: he tries a tiny punch with a very short arm. X-ray of the tail: the last bones click together one by one like a ratchet; the club swells at the end, so heavy that his front feet leave the ground. He yawns and uses the club as a pillow. Light: deep blue dusk. SFX: squeaky punch, ratchet clicks, heavy swell, thud, yawn. Badge: LAST 7 TAIL BONES = HANDLE.
7. `t7_shins` 0:44.1-0:51.8: Try three. ... T. rex has a new least favorite bone. A swing like that could break bone. Hello, Ankylosaurus!
   - visual: T. rex charges. One full second of silence: he opens one garage eyelid. The tail swings past the lens in slow motion. Hit on the shin (cartoon, no blood); T. rex's whole body shakes from foot to head, eyes cross, it hops on one leg holding its shin with arms that are too short. Hero shot: huge, low, wide, storm light behind, club dropping like a full stop. Light: storm and lightning. SFX: charge, total silence, whoosh, gong, tiny "ow" squeak, big hit on the name. Badges: TRY 3/3, then ANKYLOSAURUS.
8. `t8_neighbor` 0:51.8-0:59.2: Finally, peace and quiet. Then... the neighbor. They probably hit each other, too. So he finds a nice, quiet cave, because...
   - visual: he lies down, eyelids close. BONK. A second, purple Ankylosaurus with a flower pot hat stands there and swings again, like a noisy neighbor. He takes his pillow and walks off in a huff into a dark cave with big white pointed "rocks"; the eyes above it open. Black -> frame 1. Light: calm moon night. SFX: crickets, gong bonk, offended huff, pillow drag, one deep breath. Badge: WHAT DO WE EVOLVE NEXT? alone, cleared half a second before the loop.

## Changes since round 1 (all from Agent 2's notes)
- S1: t2 shorter, the promise comes sooner. S3: new shin joke. S4: "Then... the neighbor.", and the BONK lands on "neighbor". S2: the mouth-as-scenery gag rests for the next three Shorts.

## Voice: the speed follows the mood (owner's request)
Sleepy opening 1.0 that slows to 0.80 on "Breathing", promise 0.94-1.06, "Try one / two" 0.84, "Try three" 0.78 and one second of silence, growth lines 1.10-1.14, jokes 0.92-1.0, reveal 1.0 with a high pitch, calm ending 0.90.
A speech model hears every word right.

## Lessons from the last reviews, built in
- The template "lets out his mightiest roar -> tiny sound" is not used a third time. The end joke here is a noisy neighbor.
- No "In X seconds" countdown again: a counter of three tries instead.
- Agent 3's note on the goat: bigger face poses at the two big payoffs. Here: T. rex's hit reaction and the hero's offended look get 6-10 frames of strong pose each.
- Known overlap, on purpose: the duck Short also had a mouth that looked like scenery. Here the mouth is the hook, the loop and the last picture, so it is the frame of the story and not one joke.

## Facts and sources
- Turtle shell: grown from ribs and backbone, part of the skeleton (Hirasawa et al. 2013, Nature Communications).
- T. rex could bite through bone (Gignac & Erickson 2017, Scientific Reports: crushed bone).
- Ankylosaur armor: bones that form in the skin, called osteoderms, also on the skull (Natural History Museum, London). Bony eyelids are known from its close relative Euoplocephalus, so the script does not put a species name on that line.
- Size: about 6-8 m long, about 1.7 m high at the hips, about 5-8 tons (Carpenter 2004; Arbour & Mallon 2017). An African elephant weighs about 4-7 tons. A tall fridge is about 1.7-1.8 m.
- Full name Ankylosaurus magniventris: "magniventris" means "great belly", for the great width of the body (Brown 1908).
- The last seven tail bones form the stiff "handle" of the club (Arbour & Mallon 2017).
- Large clubs could hit hard enough to break bone (Arbour 2009, PLOS ONE), so the script says "could". T. rex lived at the same time and place, but no fossil shows this exact fight. That is cartoon.
- "They probably hit each other, too": healed side injuries on the relative Zuul (Arbour, Zanno & Evans 2022, Biology Letters).

## Scene changes (rule 9: all inside the 3D world, no trick twice in a row)
1->2 the jaws close around the lens and spit us out; 2->3 the spinning shell bounces into the lens; 3->4 a bone eyelid closes over the lens like a garage door and opens on the next place; 4->5 T. rex trips and its body falls past the lens; 5->6 the camera dives under his wide side, through the dark; 6->7 the club swings past the lens; 7->8 the shaken tree falls across the lens, night behind it; 8->1 into the black cave.
