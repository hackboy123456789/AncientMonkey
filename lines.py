# (shot_id, text, speed, pause_after_seconds[, voice])
# "Why It Sucked to Be a Therizinosaurus" REDO: one continuous comedy story in 6 parts.
# Each part ends on a cliffhanger into the next. Max one fact per part, used as gag fuel.
# Narrator: bm_george. Characters: Mom bf_emma, Dad am_onyx, Kid af_sky, Tarbo bm_lewis, Cousin am_puck, Theri bm_fable.
# [word](/phonemes/) = pronunciation override (caption keeps the word).
T = "[Therizinosaurus](/θˌɛɹɪzˌinəsˈɔɹəs/)"
TB = "[Tarbosaurus](/tˌɑɹbəsˈɔɹəs/)"
MOM, DAD, KID, TARBO, COUS, THERI = 'bf_emma', 'am_onyx', 'af_sky', 'bm_lewis', 'am_puck', 'bm_fable'
LINES = [
    # ---------------- PART 1: the only vegan in a T. rex family
    ("p1_hook", f"Meet Theri. A {T}. Born into a family of T. rexes.", 1.0, 0.4),
    ("p1_mom", "Oh look at those claws! My baby is going to be a killer!", 1.05, 0.3, MOM),
    ("p1_claws", "And the claws were huge. Nearly a meter long. The longest claws of any animal we know of. Ever.", 1.0, 0.4),
    ("p1_dinner", "So at dinner, the whole family tore into a steak. And Theri...", 1.0, 0.2),
    ("p1_salad", "ordered a salad.", 0.95, 0.5),
    ("p1_hold", "Extra leaves. Hold the meat.", 1.0, 0.4),
    ("p1_kid", "Mom! Theri is eating grass again!", 1.1, 0.3, KID),
    ("p1_mom2", "It's just a phase, sweetie.", 1.0, 0.4, MOM),
    ("p1_cliff", "Dad put down his steak. And said the scariest words a vegan can hear.", 1.0, 0.2),
    ("p1_dad", "Tomorrow. You hunt.", 0.9, 0.3, DAD),

    # ---------------- PART 2: the first hunt
    ("p2_hook", "Theri, the only vegan in a T. rex family. First hunt. Dad was so proud.", 1.0, 0.4),
    ("p2_dad", "Remember son. Sneak up. Raise the claws. Strike!", 1.0, 0.3, DAD),
    ("p2_sneak", "So Theri snuck up on a tiny lizard. Raised the claws. And...", 1.0, 0.3),
    ("p2_pet", "gave it a back scratch.", 0.95, 0.5),
    ("p2_lizard", "The lizard loved it. It came back the next day. With friends.", 1.0, 0.4),
    ("p2_dad2", "Son. That is not hunting. That is a spa.", 1.0, 0.4, DAD),
    ("p2_fact", "Because those giant claws weren't really for killing. Mostly, they were for pulling down branches. Basically, salad tongs.", 1.0, 0.4),
    ("p2_cliff", "Dad was not proud anymore. So Theri had an idea. A terrible idea.", 1.0, 0.3),

    # ---------------- PART 3: undercover turtle
    ("p3_hook", "Theri decided to run away. And become a turtle.", 1.0, 0.4),
    ("p3_fact", "Which isn't that crazy. When scientists first found those claws, they actually thought they came from a giant turtle.", 1.0, 0.4),
    ("p3_shell", "So, one shell. One fake mustache. Perfect disguise.", 1.0, 0.4),
    ("p3_pond", "The turtles at the pond looked up. And up. And up.", 1.0, 0.4),
    ("p3_problem", "The disguise had one tiny problem. Turtles are not three meters tall.", 1.0, 0.4),
    ("p3_turtle", "Hello fellow turtle. I too enjoy... being slow.", 0.95, 0.4, THERI),
    ("p3_cliff", "And that's when someone across the pond took off his sunglasses.", 1.0, 0.3),
    ("p3_tarbo", "Well well. Lunch with a mustache.", 0.95, 0.3, TARBO),

    # ---------------- PART 4: too slow to run
    ("p4_hook", f"This is {TB}. The neighbour. And he was hungry. For one fluffy, plant eating dinosaur in a turtle costume.", 1.0, 0.4),
    ("p4_run", "So Theri ran. Well. Theri tried to run.", 1.0, 0.4),
    ("p4_fact", "Eating only plants means a giant gut. So Theri was built like a pear. A pear with tiny legs.", 1.0, 0.4),
    ("p4_waddle", "Waddle. Waddle. Waddle.", 0.85, 0.4),
    ("p4_belly", "The belly got there first. The rest of Theri got there later.", 1.0, 0.4),
    ("p4_tarbo", "Take your time. Honestly. I'll wait.", 1.0, 0.3, TARBO),
    ("p4_hide", "Theri hid behind a tree. A very small tree.", 1.0, 0.4),
    ("p4_see", "I can see you.", 1.0, 0.3, TARBO),
    ("p4_no", "No you can't.", 1.0, 0.4, THERI),
    ("p4_cliff", "Then, from the bushes, a voice said...", 1.0, 0.2),
    ("p4_cousin", "Cousin! Don't worry. I've got this.", 1.1, 0.3, COUS),

    # ---------------- PART 5: attack of the fluff
    ("p5_hook", "Meet cousin Fluffy. The fluffiest dinosaur alive.", 1.0, 0.4),
    ("p5_fact", "That part's real. A close cousin was found with long fuzzy feathers. So Theri was probably fluffy too.", 1.0, 0.4),
    ("p5_plan", "Fluffy's plan? Puff up. Look big. Look scary.", 1.0, 0.4),
    ("p5_poof", "Poof!", 1.0, 0.4),
    ("p5_air", "Fluff everywhere. Fluff in the air. Fluff in the bad guy's nose.", 1.0, 0.4),
    ("p5_result", "They did not look scary. They looked like two angry pillows.", 1.0, 0.4),
    ("p5_rawr", "Be afraid. Very afraid.", 1.15, 0.4, COUS),
    ("p5_tarbo", "Oh this is the best day of my life.", 1.0, 0.4, TARBO),
    ("p5_cliff", "He opened his jaws. Fluffy fainted. And Theri finally did something nobody expected.", 1.0, 0.3),

    # ---------------- PART 6: the claws finally work
    ("p6_hook", "Theri raised the claws. All six of them.", 1.0, 0.4),
    ("p6_fact", "And scientists think that was the claws' other job. Not hunting. Telling bullies to back off.", 1.0, 0.4),
    ("p6_tarbo", "Okay. Okay. Nobody needs to get scythed. I'm leaving.", 1.05, 0.4, TARBO),
    ("p6_family", "Just then, the family showed up. Mom saw everything.", 1.0, 0.3),
    ("p6_cousinrex", "Oh. Hey, cousin Rex.", 1.0, 0.3, TARBO),
    ("p6_lawn", "Get off my lawn.", 0.95, 0.4, DAD),
    ("p6_mom", "That's my baby!", 1.05, 0.4, MOM),
    ("p6_dad1", "Fine. That was pretty cool.", 1.0, 0.4, DAD),
    ("p6_end", "So that night, Theri cooked dinner for everyone. Salad. Dad hated it. But he ate it.", 1.0, 0.4),
    ("p6_dad", "Pass the... fern dressing.", 0.9, 0.4, DAD),
    ("p6_out", f"It still sucked to be a {T}. But only a little.", 1.0, 0.3),
]

# On-screen hook text at frame 1 (3-6 words) per part.
HOOK_TEXT = [
    "VEGAN IN A T. REX FAMILY",
    "DAD'S FIRST HUNTING LESSON",
    "UNDERCOVER AS A TURTLE",
    "TOO SLOW TO RUN",
    "ATTACK OF THE FLUFF",
    "THE CLAWS FINALLY WORK",
]
TITLES = [
    "The Only Vegan in a T. Rex Family 🥗 Therizinosaurus Part 1/6",
    "Dad's First Hunting Lesson 🦖 Therizinosaurus Part 2/6",
    "Undercover Turtle 🐢 Therizinosaurus Part 3/6",
    "Too Slow to Run 🍐 Therizinosaurus Part 4/6",
    "Attack of the Fluff 🐣 Therizinosaurus Part 5/6",
    "The Claws Finally Work 💪 Therizinosaurus Part 6/6",
]
# Costume / accessory notes per part (for shots + review)
NOTES = {
    1: "Mom: subtle lipstick, lashes, pearls, curlers. Dad: tie. Kid: backwards cap. Dinner table, steak vs salad bowl.",
    2: "Dad hunting lesson; tiny lizard gets a back scratch, returns with friends; Theri pulls a branch with claws (fact).",
    3: "Costume poof: turtle shell + Groucho glasses/mustache. Pond with real turtles staring up. Tarbo removes sunglasses.",
    4: "Tarbo (sunglasses) strolls; Theri waddles (belly bounce). On p4_belly the bounce pops the shell off and it rolls away; the fake mustache stays on until Part 6. Hides behind a skinny sapling.",
    5: "Cousin Fluffy (small, very fluffy). Both POOF into fluff balls (fluff=1.0). Tarbo laughs. Fluffy faints.",
    6: "Claws up, Tarbo backs off hands-up; he greets Dad (cousin Rex), Dad shoos him. Family arrives. Theri in chef hat serving salad; on 'Pass the... fern dressing' the fake mustache falls into the salad.",
}

# Fact lines: 2-3 visual beats each (owner rule 2: a cut or move every 2-3 s).
BEATS = {
    "p1_claws": ["close-up: claw unfolds with a 'shing'", "MEASURING TAPE pops along the claw: ~1 m", "Mom swoons, Kid hides behind Dad"],
    "p2_fact": ["claw hooks a branch and pulls it down", "text pop: SALAD TONGS", "lizard in a tiny spa towel, cucumber slices on eyes"],
    "p3_fact": ["old-timey sepia 'scientist' card holding one claw", "thought bubble: a giant turtle with the claws", "smash cut back: Theri nodding, 'makes sense'"],
    "p4_fact": ["side view: belly slowly swings", "pear graphic slides in next to Theri, same shape", "low shot: tiny legs paddling"],
    "p5_fact": ["fossil card: feathered cousin slab", "Fluffy poses proudly, fluff wobbling", "Theri checks its own arm fuzz"],
    "p6_fact": ["six claws catch the sun, one by one", "Tarbo's sunglasses slide down his snout", "Tarbo backs away, tiny arms up"],
}
# Pronunciation: the hero's name is THERR-ee in every voice.
import re as _re
def _theri(t):
    t = _re.sub(r"(?<!\[)\bTheri's\b", "[Theri's](/θˈɛɹiz/)", t)
    t = _re.sub(r"(?<!\[)\bTheri\b(?!')", "[Theri](/θˈɛɹi/)", t)
    return t
LINES = [(r[0], _theri(r[1])) + tuple(r[2:]) for r in LINES]
