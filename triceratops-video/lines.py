# (shot_id, text, speed, pause_after_seconds)
# speed: Kokoro speed factor. <1 slower (drama / important facts), >1 faster (action / surprise).
# "..." inside text = short suspense pause (handled by splitting into sub-clips with a gap).
LINES = [
    # ---------------- HOOK
    ("hook_storm", "Sixty-six million years ago... the most terrifying predator on Earth... was hungry.", 0.82, 0.5),
    ("hook_trex", "Tyrannosaurus rex. Six tons of teeth and muscle. Nothing could stop it.", 0.92, 0.4),
    ("hook_charge", "Nothing... except THIS.", 0.85, 0.3),
    ("hook_title", "Meet Triceratops. The dinosaur that fought back!", 1.0, 1.2),

    # ---------------- LOOKS
    ("look_reveal", "Picture a tank... built by nature. A huge bony shield. A sharp beak like a parrot's. And three massive horns!", 1.0, 0.4),
    ("look_horns", "Its name literally means three-horned face. And trust me... you did not want to be on the wrong end of that face.", 1.08, 0.5),

    # ---------------- SIZE
    ("size_walk", "Triceratops was enormous. Up to nine meters long, and as heavy as twelve tons. That's more than two African elephants!", 1.12, 0.4),
    ("size_skull", "And its skull? One of the biggest skulls of any land animal... EVER. Over two meters long!", 0.95, 0.6),

    # ---------------- FOOD
    ("food_graze", "But here's the twist. This armored giant... was a plant eater.", 0.9, 0.3),
    ("food_teeth", "Its beak snipped through tough plants, and behind it were rows of up to eight hundred teeth, stacked like shingles, constantly growing and replacing themselves!", 1.15, 0.4),
    ("food_forest", "Its head hung low to the ground, perfect for munching ferns, cycads, and palms, wandering the forests of North America in search of its next meal.", 1.0, 0.6),

    # ---------------- HORNS & FRILL
    ("frill_meet", "So what were those horns and that giant frill really for?", 0.92, 0.3),
    ("frill_lock", "Fighting! Scientists found healed wounds on Triceratops skulls, and they match the horns of... other Triceratops. They locked horns and shoved, like giant prehistoric bulls!", 1.12, 0.4),
    ("frill_show", "And the frill? It may have been a living billboard. Bright colors and patterns, to show off to rivals... and to impress a mate.", 0.95, 0.6),

    # ---------------- DEFENSE vs T. REX
    ("trex_appear", "But one enemy was far more dangerous...", 0.8, 0.8),
    ("trex_standoff", "When T. rex attacked, Triceratops didn't run. It turned... lowered its head... and pointed three spears straight at its attacker.", 0.88, 0.3),
    ("trex_charge", "Twelve tons of muscle, charging forward with meter-long horns. One hit could smash ribs and end the fight!", 1.18, 0.5),
    ("trex_fossil", "And we know these battles really happened. Fossils show T. rex bite marks on Triceratops bones. One Triceratops even had a horn bitten clean off... and it HEALED. It survived!", 0.98, 0.7),

    # ---------------- FACTS
    ("fact_baby", "Here's something wild. Baby Triceratops had tiny horns that curved backward. As they grew up, the horns slowly turned to point forward!", 1.08, 0.5),
    ("fact_last", "And Triceratops was one of the very last dinosaurs. It was still walking the Earth... when the asteroid hit.", 0.88, 0.8),

    # ---------------- DISCOVERY
    ("disc_dig", "In 1887, near Denver, scientists dug up a pair of giant horns. The famous paleontologist Othniel Marsh studied them... and decided they belonged to... a giant bison.", 1.0, 0.4),
    ("disc_skull", "Oops! Two years later, a complete skull turned up, and Marsh realized his mistake. He named it Triceratops.", 1.08, 0.4),
    ("disc_museum", "Since then, hundreds of fossils have been found, making Triceratops one of the best understood dinosaurs on the planet.", 0.98, 0.7),

    # ---------------- ENDING
    ("end_fact", "And here's the most mind-blowing fact of all. Triceratops lived so recently... that it was closer in time to us... than to Stegosaurus!", 0.9, 0.6),
    ("end_hero", "Three horns. One giant shield. And a dinosaur that stood its ground until the very end. Triceratops.", 0.85, 2.0),
]
