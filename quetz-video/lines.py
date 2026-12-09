# (shot_id, text, speed, pause_after_seconds)
# speed: Kokoro speed. <1 slower (drama / sarcasm), >1 faster (rants, panic).
# "..." = comedic beat (short silence). Empty text = silent gag of `pause` seconds.
LINES = [
    # ---------------- HOOK
    ("hook_cliff", "Imagine being as tall as a giraffe... with wings as wide as a fighter jet.", 0.95, 0.3),
    ("hook_cliff2", "Sounds awesome, right? You're basically a prehistoric airplane. The king of the sky!", 1.08, 0.2),
    ("hook_fail", "Yeah... about that.", 0.85, 2.4),
    ("hook_title", "This is Quetzalcoatlus. And today, we find out why it absolutely sucked to be one.", 1.05, 0.9),

    # ---------------- INTRO
    ("intro_name", "Problem number one. The name. Quetzalcoatlus. Named after an Aztec god. Nobody can spell it. Nobody can say it. Its own mom probably just called it... hey, you.", 1.1, 0.5),
    ("intro_texas", "Its bones were found in Texas, in nineteen seventy one, by a college student. Because of course the biggest flying thing ever was found in Texas.", 1.12, 0.5),
    ("intro_notdino", "Problem number two. It's not even a dinosaur! It's a pterosaur. It lived right next to dinosaurs for millions of years... and still never got invited to the group chat.", 1.1, 0.5),
    ("intro_size", "Standing up, it was as tall as a giraffe. Its head was longer than you are tall. And its wings? About ten meters across. That's a small airplane... with a face.", 1.05, 0.5),
    ("intro_weight", "But here's the best part. It weighed only about two hundred and fifty kilos, because its bones were hollow. That's right. The biggest flying animal of all time... was built like a pool noodle.", 1.08, 0.7),

    # ---------------- FLYING
    ("fly_takeoff", "So how do you get a giraffe-sized pool noodle into the air? Scientists think it launched itself with its arms! Like a pole vaulter! Every. Single. Time.", 1.12, 0.3),
    ("fly_lunch", "Imagine doing a full Olympic pole vault... just to go get lunch.", 0.95, 0.4),
    ("fly_fail", "And if you messed it up...", 0.9, 1.6),
    ("fly_fail2", "Everyone saw.", 0.8, 0.8),
    ("fly_soar", "But once it was up there? Oh, it was glorious. It could soar for hours on warm air, like a giant, ten meter kite, silently judging everything below.", 1.0, 0.5),
    ("fly_land", "Then came the landing. Which, for something this size, was less graceful touchdown... and more controlled emergency.", 1.05, 1.2),

    # ---------------- FOOD
    ("food_walk", "Now, you'd think a flying giant would dive into the sea like a pelican. Nope! Scientists think it mostly walked around on the ground. On all fours. With its wings folded up like a giant, angry umbrella.", 1.12, 0.4),
    ("food_hunt", "It stalked through the ferns like a nightmare stork, looking for small animals to snatch with its huge, toothless beak.", 1.02, 0.4),
    ("food_gulp", "No teeth means no chewing. So everything went down whole. Baby dinosaur? Gulp. Lizard? Gulp. Your self-esteem? ...Gulp.", 1.08, 0.6),
    ("food_neck", "And that enormous neck? Super stiff. It couldn't bend it much. So turning around to look at something was basically a five point turn.", 1.08, 0.7),

    # ---------------- PREDATORS & SURVIVAL
    ("pred_baby", "And then, there were the neighbors. As a baby, you were basically a snack with legs. Everything wanted to eat you.", 1.08, 0.4),
    ("pred_adult", "As an adult, most predators left you alone, because, let's be honest, you looked like a nightmare made of tent poles.", 1.08, 0.4),
    ("pred_trex", "But Tyrannosaurus? Lived in the same area. And it was not picky. Now picture running away from that... while walking on your hands.", 1.0, 0.3),
    ("pred_vault", "Your only escape plan? A full Olympic pole vault. Under pressure. With a T. rex watching. No pressure!", 1.15, 0.6),
    ("pred_storm", "Oh, and storms? When you're basically a living hang glider, a strong gust of wind isn't weather. It's a kidnapping.", 1.05, 1.0),

    # ---------------- ENDING
    ("end_asteroid", "And then, after millions of years of awkward takeoffs, stiff necks and swallowing things whole... sixty six million years ago... the asteroid hit.", 0.92, 1.2),
    ("end_birds", "Every last pterosaur was gone. And who got the sky instead? ...Birds. Basically... pigeons.", 0.95, 0.6),
    ("end_final", "So yes. Being a Quetzalcoatlus meant being the biggest flyer in the history of planet Earth... and still getting replaced by a pigeon.", 1.0, 0.6),
    ("end_outro", "Rest in peace, big guy. You were a legend. A weird, wobbly, pool noodle legend.", 0.95, 2.2),
]
