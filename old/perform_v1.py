"""Sentences of the hamster Short. Row: (sentence, tempo wish, -, -, pause after in s). The voice engine is voice/say_q.py (our own designed voice G)."""
S = {
 'h1_ball': [("This hamster rolled too far.", 1.0, 0, 0, 0.18), ("Way too far.", 0.94, 0, 0, 0.18), ("Back to the dinosaurs!", 1.02, 0, 0, 0.3), ("And this hungry dinosaur thinks he's candy.", 1.0, 0, 0, 0.22), ("Still in the wrapper.", 0.94, 0, 0, 0.36)],
 'h2_grow': [("So, step one. Get big!", 1.04, 0, 0, 0.24), ("Big as a dog.", 1.04, 0, 0, 0.22), ("Big as a cow!", 1.04, 0, 0, 0.4), ("Bye bye, ball.", 0.92, 0, 0, 0.44)],
 'h3_legs': [("But big animals need big food.", 1.04, 0, 0, 0.16), ("And the good leaves are way up there.", 1.0, 0, 0, 0.28), ("So his front legs get long.", 1.04, 0, 0, 0.12), ("Longer than his back legs!", 1.04, 0, 0, 0.26), ("Now he's a slide.", 0.96, 0, 0, 0.7)],
 'h4_neck': [("Still too short.", 1.0, 0, 0, 0.16), ("So, long neck!", 1.04, 0, 0, 0.2), ("Longer.", 1.0, 0, 0, 0.24), ("Too long!", 1.04, 0, 0, 0.36), ("Now he eats the whole tree.", 1.04, 0, 0, 0.16), ("He doesn't chew.", 0.98, 0, 0, 0.26), ("Hamsters keep food in their cheeks.", 1.04, 0, 0, 0.16), ("He keeps a forest.", 0.94, 0, 0, 0.4)],
 'h5_bite': [("And the hungry dinosaur?", 1.0, 0, 0, 0.24), ("Still hungry.", 0.96, 0, 0, 0.46), ("He bites!", 1.06, 0, 0, 0.5), ("Ouch.", 0.96, 0, 0, 0.3), ("He lost a tooth.", 0.98, 0, 0, 0.24), ("It's like biting a house.", 0.96, 0, 0, 0.5)],
 'h6_hello': [("Hello, Brachiosaurus!", 0.96, 0, 0, 0.5), ("Tall as two houses.", 1.02, 0, 0, 0.18), ("Heavy as six elephants.", 1.02, 0, 0, 0.26), ("Nobody calls him candy now.", 0.96, 0, 0, 0.46)],
 'h7_push': [("But he misses his ball.", 0.92, 0, 0, 0.55), ("So he gets a bigger one.", 1.02, 0, 0, 0.5), ("Now he just needs one little push.", 0.96, 0, 0, 0.3)],
}
if __name__ == '__main__': print('words', sum(len(r[0].split()) for v in S.values() for r in v), 'pauses', round(sum(r[4] for v in S.values() for r in v), 1))
