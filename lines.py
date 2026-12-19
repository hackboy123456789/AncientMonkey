# (shot_id, text, speed, pause_after_seconds)
# Therizinosaurus 6 Shorts. Rules: STYLE.md (hook text frame 1, loop ending).
# Round 2: Agent 2 round-1 fixes S26-S35. Round 4: timing (speeds <=1.0, pauses >=0.5, p4_flee +3 words) so every part is >=30 s.
# Each part's last line leads straight back into its own hook line.
# [word](/phonemes/) = pronunciation override (caption keeps the word).
T = "[Therizinosaurus](/θˌɛɹɪzˌinəsˈɔɹəs/)"
LINES = [
    # ---------------- PART 1: giant claws, ate plants
    ("p1_hook", "Meter long claws. Ate salad.", 1.0, 0.5),
    ("p1_title", f"This is {T}. And it really sucked to be one.", 1.0, 0.5),
    ("p1_claws", "Each hand had three claws, and the biggest one was nearly a meter long, counting its horn covering. The longest claws of any animal we know of. Ever.", 1.0, 0.5),
    ("p1_scary", "Claws like that should belong to the scariest killer in history. Something that rips dinosaurs in half.", 1.0, 0.5),
    ("p1_leaves", "Nope. It used them to pull down branches... and eat the leaves. Like a five tonne goat with kitchen knives.", 1.0, 0.5),
    ("p1_loop", "So if anyone asks what this monster did all day, tell them...", 1.0, 0.1),

    # ---------------- PART 2: thought it was a turtle
    ("p2_hook", "Scientists thought it was a turtle.", 1.0, 0.5),
    ("p2_find", "In the nineteen forties, scientists in Mongolia dug up some giant claws. Just claws. No skull, no body.", 1.0, 0.5),
    ("p2_turtle", "So in nineteen fifty four, they decided the claws came from a huge turtle like reptile. Maybe one that cut seaweed. Under water.", 1.0, 0.5),
    ("p2_name", f"That's where the name comes from. {T} means scythe lizard.", 1.0, 0.5),
    ("p2_truth", "It took decades of new bones to figure out the truth. It wasn't a turtle. It was a dinosaur. A dinosaur that started its career... as a turtle.", 1.0, 0.5),
    ("p2_loop", "So the biggest claws in history spent their first years... on a turtle. Because...", 1.0, 0.1),

    # ---------------- PART 3: meat-eater family, went vegetarian
    ("p3_hook", "Born into a family of meat eaters.", 1.0, 0.5),
    ("p3_family", f"{T} was a theropod. The same big group as Tyrannosaurus and Velociraptor. Sharp teeth, fast legs, meat for every meal.", 1.0, 0.5),
    ("p3_switch", "But its branch of the family went the other way. Small leaf shaped teeth. A beak at the front. And a menu of... plants.", 1.0, 0.5),
    ("p3_dinner", "Imagine family dinner. Everyone's tearing into a steak... and you're over there with a bowl of ferns.", 1.0, 0.5),
    ("p3_salt", "T. rex asks for the salt. You ask for the... fern dressing.", 1.0, 0.5),
    ("p3_loop", "No wonder it never got invited back. Because...", 1.0, 0.1),

    # ---------------- PART 4: pot belly, slow
    ("p4_hook", "Built like a pear. With claws.", 1.0, 0.5),
    ("p4_body", f"{T} ate leaves, and leaves are hard to digest. So it needed a giant gut. Its hips were wide and pushed back to hold a big round belly.", 1.0, 0.5),
    ("p4_slow", "Short legs, a long neck, a tiny head, and a huge pot belly. It was probably a slow walker. A very slow walker.", 1.0, 0.5),
    ("p4_flee", "So when trouble showed up, running away was not really an option. It was more of a waddle. A sad, slow waddle.", 1.0, 0.5),
    ("p4_loop", "Ten meters long. Five tonnes. Claws like swords. And from the side? Honestly...", 1.0, 0.1),

    # ---------------- PART 5: probably fuzzy
    ("p5_hook", "Giant scary dinosaur. Covered in fluff.", 1.0, 0.5),
    ("p5_cousin", "A smaller cousin called [Beipiaosaurus](/bˌApjˌaʊsˈɔɹəs/) was found with feathers still preserved. Long, fuzzy, hair like feathers.", 1.0, 0.5),
    ("p5_duck", "Basically... a giant duckling with attitude.", 1.0, 0.5),
    ("p5_fuzz", f"So {T} probably had some fuzz too. Maybe a lot. Picture it. Ten meters of fluffy dinosaur.", 1.0, 0.5),
    ("p5_scary", "Knife claws. Pot belly. Tiny head. And the fluff of a giant chick. Nobody knew whether to run... or hug it.", 1.0, 0.5),
    ("p5_loop", "Scientists still argue about how fluffy it was. But their best guess?...", 1.0, 0.1),

    # ---------------- PART 6: neighbour Tarbosaurus
    ("p6_hook", "It lived next door to a T. rex lookalike.", 1.0, 0.5),
    ("p6_where", f"About seventy million years ago, {T} lived in what's now Mongolia. And so did [Tarbosaurus](/tˌɑɹbəsˈɔɹəs/). A ten meter predator, and a close relative of T. rex.", 1.0, 0.5),
    ("p6_defend", "That's probably where the claws finally came in handy. Not for hunting. For telling Tarbosaurus to back off.", 1.0, 0.5),
    ("p6_standoff", "Picture it. A slow, fluffy, pot bellied plant eater... standing its ground with three meter long kitchen knives. Okay. One meter. Still.", 1.0, 0.5),
    ("p6_loop", "So life was tough. Slow, fluffy, and always one bad day from being lunch. All because...", 1.0, 0.1),
]

# On-screen hook text at frame 1 (3-6 words) per part.
HOOK_TEXT = [
    "METER-LONG CLAWS. ATE SALAD.",
    "THEY THOUGHT IT WAS A TURTLE",
    "BORN INTO A MEAT-EATING FAMILY",
    "BUILT LIKE A PEAR",
    "GIANT DINOSAUR. COVERED IN FLUFF",
    "NEXT DOOR TO A T. REX LOOKALIKE",
]
TITLES = [
    "Meter-Long Claws, Ate Salad 🥗 Therizinosaurus Part 1/6",
    "They Thought It Was a Turtle 🐢 Therizinosaurus Part 2/6",
    "The Vegetarian of a Meat-Eating Family 🥩 Therizinosaurus Part 3/6",
    "Built Like a Pear 🍐 Therizinosaurus Part 4/6",
    "A Giant Fluffy Dinosaur 🐣 Therizinosaurus Part 5/6",
    "Next Door to a T. Rex Lookalike 🦖 Therizinosaurus Part 6/6",
]
