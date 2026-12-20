# (shot_id, text, speed, pause_after_seconds[, voice])
# "Could a Pigeon Become a Raptor?" - one continuous 3D transformation (format inspired by the owner's reference channel;
# all lines original). Beats: PROBLEM -> one fact -> "So he grows..." -> "Now he...". Narrator: bm_george.
VR = "Velociraptor"   # en-GB G2P: vɪlˌɒsɪɹˈaptə (checked)
PC = "Protoceratops"  # en-GB G2P: pɹˌQtQsˈɛɹətɒps (checked)
LINES = [
    ("b1_drop", "Seventy five million years ago. One pigeon. Big problem. No people. No bread crumbs. Nobody to steal fries from.", 1.05, 0.25),
    ("b2_snack", "And everything with teeth is looking at him like he's the snack.", 1.05, 0.25),
    ("b3_size", "So he bulks up. From pigeon size... to turkey size. That's it.", 1.05, 0.2),
    ("b4_movie", f"Because that's how big a real {VR} was. The movies lied.", 1.05, 0.25),
    ("b5_teeth", "But a beak is useless in a fight. So he swaps it for a snout full of teeth. Serrated. Like tiny steak knives. Now he's dangerous. Ish.", 1.05, 0.25),
    ("b6_tail", "He keeps falling on his face when he runs. So he sprouts a long, stiff tail, braced with bony rods. Now he can turn on a dime.", 1.05, 0.25),
    ("b7_arms", "His wings can't fly anymore, so they turn into arms with three hooked claws. But he keeps the feathers.", 1.05, 0.2),
    ("b8_quill", f"{VR} really had them. Scientists found the little bumps where the feathers plugged into the bone. He still can't fly... but he looks fabulous.", 1.05, 0.25),
    ("b9_claw", "Last upgrade. One giant curved claw on each foot, held up off the ground so it never gets blunt. Now he's a raptor. Not the eagle kind.", 1.05, 0.25),
    ("b10_fight", f"So he picks a fight with a {PC}. Bad idea. We have a fossil of exactly that fight. Both of them. Stuck. Forever.", 1.05, 0.25),
    ("b11_end", "One pigeon went in. A raptor came out. And he still wants your fries.", 1.05, 0.1),
]
HOOK_TEXT = ["PIGEON TO RAPTOR?"]
TITLES = ["Could a Pigeon Become a Velociraptor? 🦖"]
NOTES = {
    "b1_drop": "Cute cartoon pigeon (big eyes) lands in a warm Cretaceous Mongolian scrub-desert: ferns, cycads, a few conifers, dunes behind. Looks around for crumbs.",
    "b2_snack": "Shadows / eyes in the bushes; a small toothy dinosaur silhouette licks its lips. Pigeon gulps.",
    "b3_size": "GROW beat: pigeon scales up with a pop to turkey size (camera pulls back to keep framing). Caption beat 'That's it.' = deadpan pause.",
    "b4_movie": "Size card: a movie-style giant raptor silhouette crossed out next to a turkey-sized one (2D overlay).",
    "b5_teeth": "TEETH beat: beak morphs into a toothy snout; pigeon grins, checks teeth.",
    "b6_tail": "TAIL beat: trips face-first, then long stiff tail grows; runs and turns sharply.",
    "b7_arms": "ARMS beat: wings stretch into feathered arms, three hooked claws pop out.",
    "b8_quill": "Close-up of the arm; overlay of the ulna with quill knobs dots (2D).",
    "b9_claw": "CLAW beat: sickle claw on the second toe grows and flicks up. Hero pose, low angle.",
    "b10_fight": "Protoceratops (beaked, frilled, sheep-sized) steps in. Freeze-frame turns to stone: 'Fighting Dinosaurs' fossil pose (2D/sepia tint).",
    "b11_end": "Back to the raptor; it spots a french fry, eyes widen. Loops to the drop.",
}
