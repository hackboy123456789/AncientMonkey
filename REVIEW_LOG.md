# Penguin to Quetzalcoatlus: review log
Five rounds. Each round: watch all pictures in order, write what is wrong, fix it, look again.

## Round 0: shot tests
- All 31 shots tested as single pictures (6 sheets). Fixed: beam, heads out of the picture, giraffe in front of the hero, price tag too small, mosasaur seen from behind, skeleton too bright, all eight scene changes built from real things in the world.

## Round 1: scene changes (first full draft, 705 pictures, 6 pictures on each side of every cut)
| Found | Fix |
|---|---|
| Belly change (scene 3 to 4) did not cover the lens; the side of his body was seen | No camera swing there, he floats right up to the lens: full cover in both halves |
| Feather change (5 to 6) looked like paper shards | Twice as many feathers, half the size |
| Wing change (4 to 5) ended in a straight edge | Scalloped wing edge |

## Round 2: first 3 seconds and swipe risk
| Found | Fix |
|---|---|
| Opening shot stood almost still (26 of 28 pictures) | Hop with snow puff, camera pushes in to his face, body sways |
| No danger in the first 4 seconds | The mosasaur rises behind him at 0.8 s, stares, blinks, sinks; low rumble. He waves and sees nothing |
| Still pictures 14.3 % (limit 3.5) | Stronger pushes and swings in 14 shots |
| Ring shot was one flat picture | Camera now rides from his face along the wing to the ring and price tag, then back to his face |
| Cloud bits looked like eggs | Thin wisps that streak past |
| The wink on "not even a dinosaur" could not be seen | Camera close on the near eye |

## Round 3: movement and models (draft 2, 709 pictures, still pictures 2.9 %)
| Found | Fix |
|---|---|
| Yellow brows floated above the head | Lower and smaller lift: they sit on the feathers |
| Penguin cut by the left edge in 4 shots (2b, 2c, 4b, 4d) | Camera aims at him |
| Price tag hidden under the word on screen | Ring and tag sit higher in the picture |
| Cloud streaks crossed his face in the wink shot | Streaks pass behind him only |
| Juice glass hid his eye at "taught him" | The glass slides off his beak and falls: extra joke, both eyes free |
| Landing had no face | Camera drops to his stuck, cross-eyed face |
| Water rings at the jump too thick | Half as strong; the mosasaur below is bigger |
| Name badge only repeated the word | Now says how to say it: KET-SAL-KOH-AT-LUS |

## Round 4: sound and captions
Checked: speech model on the full mix (every word heard, the name too), voice against effects for each single word, loudness, captions against hands, props and faces.
| Found | Fix |
|---|---|
| Effects closer than 5 dB to "So", "The", "for", "Quetzalcoatlus" | Those effects lower or two frames earlier |
| New jokes had no sound | Glass slide and clink, squeak on the crossed eyes, low rumble when the monster rises in the hook |
| Caption over the price tag | Fixed in round 3 by the camera |
Voice -17 before the mix, music 17 to 18 dB under it, mix -14.4 LUFS, peak -2 dB.

## Round 5: one full watch as a new viewer (draft 3, with sound and texts)
| Found | Fix |
|---|---|
| Still pictures 5.1 % when texts are on top (limit 3.5): hook, bus shot, balloon, queue | Stronger camera moves there |
| Last joke: his stuck face was hidden by snow balls and looked away | Fine crumbs, camera one step closer, one flat stare right at the viewer, bow tie turned to us |
| Queue scene too calm for 0.7 s | Camera starts to move earlier, he blinks |

Story check without sound: ticket, monster, jump, bones, wings, ring, giant, launch, clouds, crash, next one. Every step can be read.

## Agent 3 on draft 4: APPROVE for the full render (8/7/8), five small notes, all fixed
| Note | Fix |
|---|---|
| V1 big model looks thinner and cheaper than the penguin | Arms, legs, neck and body thicker, 7,000 feathers on each arm, feathered legs, wing skin with real thickness |
| V2 the arm push is not shown | New staging: crouch, hands planted, elbows straighten, hind legs swing up, ice breaks after he leaves |
| V3 the stuck stare cannot be read | New shot right in front of his face, both eyes, flat lids, 0.96 s, the queue stares behind him |
| V4 wing wipe looks like a flat band | His feathered arm sweeps past the lens with the wing skin behind it |
| V5 loop start 9.4 dB louder than the end | Now 1.2 dB |
| Swipe risk 0:28 to 0:30 | Mosasaur is there faster, new badge joke TODAY'S MENU: WINGS |
| Long badge | BIGGEST KNOWN FLYER |

## Voice study (owner asked: match the narrator of the top Shorts in this style)
Studied: the reference Short's sound, transcripts of 5 Shorts from the reference channel, and 11 popular stock AI voices.
Pitch p25/p50/p75 in Hz and pitch swing (first 24 s):
- reference narrator: 121 / 145 / 195, swing 5.4 st; young American man, chatty, 2.8-3.0 words/s, almost no gaps
- our old voice (own_A): 120 / 142 / 162, swing 3.6 st: same pitch, much flatter
- new voice (own_D = .6 am_puck + .2 am_michael + .2 am_fenrir, LIVE 1.33): test lines 122 / 151 / 186, swing 5.1 st
Own mix, not a clone. ElevenLabs free-plan sound may not be used commercially, so stock voices stayed samples only.
Every sentence keeps its old length (word shifts <= .056 s), so the running render stays valid. Script words unchanged.
Build: SEGDIR=voice/segD FIT=voice/seg LIVE=1.33 UP=.1 VOICE=voicetest/own_D.pt perform.py say 0 1; then join with OUTV=voice/D OUTT=voice/D/timeline.json; mix with VOICEWAV=voice/D/voice.wav.
Waiting for the owner's ear before it goes into the final mix.

### Voice E (owner: own voice, 148 Hz, everything else like the reference style)
Own mix (own_D pack), tuned to measured delivery, not cloned. Build: ./voice_E.sh, then VOICEWAV=voice/E/voice.wav audio/make_audio.py.
- reference voice, music removed: pitch p10-p90 106/125/150/183/213, swing 4.6 st, bands -6.7 -4.8 -7.5 -8.9 -11.2 -11.3 dB, loudness spread 6.5 dB
- voice E: about 104/117/148/185/207, swing 4.8 st, bands -6.2 -5.3 -7.2 -9.6 -10.6 -11.4 dB, spread 6.7 dB
- still different: he talks 2.9 words/s, we 3.35 (sentence lengths are locked to the running render)
Replaces voice D as the candidate. Waiting for the owner's ear.

### Voice F (owner: "a little bit deeper")
Voice E, 1.2 semitones lower (middle 137 Hz, was 148) and a slightly longer throat (FORM .985, was 1.03). Swing 4.9 st, same sentence timing. Build: ./voice_F.sh, then VOICEWAV=voice/F/voice.wav audio/make_audio.py. Waiting for the owner's ear.

### Voice G (owner: "something about the voice sounds robotic")
Likely cause in D, E, F: the WORLD vocoder rebuild used to bend the pitch, plus heavy treble EQ. G has no vocoder. Throat half of own_D + acting half .55 am_fenrir / .45 own (pushed 1.35), generated straight by Kokoro, then resampled about 1.2 semitones down; light EQ.
Middle 137 Hz, swing 3.6 st (F was 4.9), all words heard, same sentence timing (worst word move .074 s). Build: ./voice_G.sh, then VOICEWAV=voice/G/voice.wav audio/make_audio.py. Waiting for the owner's ear.

### Voice H (owner: "make the voice more like Greg")
Delivery only, still our own throat mix, no vocoder. Livelier acting half (.6 am_fenrir + .4 am_michael, pushed x2 from the average), line-by-line mood .6, clearer EQ, "pole-vaults" spelled by sound.
Middle 141 Hz (reference 150, owner wanted deeper), swing 4.0 st (G 3.6, reference 4.6), 1-4 kHz bands -10.6/-12.5 dB (G -12.6/-14.3, reference -8.9/-11.2). Speed still 3.35 words/s against 2.9: locked by the render. Build: ./voice_H.sh, then VOICEWAV=voice/H/voice.wav audio/make_audio.py.

## Final render (voice H)
1411 frames, 58.79 s, 1080x1920, decode clean, no black, no freeze, no one-frame jumps. Still frames 2.4 % (limit 3.5). -14.5 LUFS, peak -3.1 dBFS, music 17.7 dB under the voice. Loop step 0.7 dB. Speech check: all words heard. Voice H still needs the owner's ear.

### Voice I (owner: "use the new voice but put the hz at 149")
Voice H played a little higher: middle 149.2 Hz, swing 4.1 st. Same words, same sentence timing (worst word move .094 s). Build: ./voice_I.sh. Final file: upload/penguin_quetzalcoatlus_v2.mp4 (picture frames unchanged from v1, captions follow the new word times).

### Voice K (owner: "the voice gets deeper and lighter sometimes, keep it the same as it is in the start")
Causes in H and I: the per-line mood shift moved pitch and throat together, and the voice pack holds a slightly different throat for each line length (likeness .89 for short lines). K: throat locked to the first line's row, no mood shift, five acting takes per sentence and the one nearest 154 Hz kept.
Middle pitch between lines spreads .47 st (I: 1.65). Voice fingerprint of scenes 2-8 against scene 1: mean .936, worst .913 (I: .916 / .873). Middle 150.5 Hz, swing 4.2 st, all words heard. Build: ./voice_K.sh. Waiting for the owner's ear, then Agent 3.
Final build: AAC at 256k made one false spike (+2.4 dBFS at 19.1 s); 320k is clean (peak -3.5). mkprev.sh now uses 320k.

### Voice Q (owner: "try smth more like Greg")
New engine: Qwen3-TTS 1.7B VoiceDesign (Apache-2.0, runs here on CPU, about 5.5 s of work per second of speech; /home/user/qvenv). Voices are made from a written description only, no reference audio goes in. voice/design.py holds the descriptions.
Six tries; G is nearest in delivery: middle 155 Hz raw (reference 150), swing 3.8 to 4.0 st, bands after a light EQ within 1 dB of the reference, loudness spread 5.6 dB (6.5). 17.3 s for the first 43 words, the locked timeline gives 13.4 s, so this Short needs tighter pauses and quicker lines. Waiting for the owner's ear.
Later finding: with this engine the same description and seed give a different speaker when the text changes (147 Hz became 161 Hz in a test). So sample G does not promise that voice for the full script. Make several takes of the full penguin script and choose among those.

### Voice Q full (owner picked "NEW VOICE" from the comparison clip)
Our designed voice G reads the whole script. Its own synthetic clip (voice/Q/G1.wav, made from words only) is the only reference audio, so every line is the same speaker (Qwen3-TTS Base, Apache-2.0). 4 takes of every sentence, 10 takes of the eleven that sat off pitch; voice/pickq.py + voice/joinq.py choose and place them. No speed change on any line, every shot starts on its old frame.
Voice: middle 150 Hz, p10-p90 118-195, scenes against scene 1 mean .943, worst .917. All 175 words right in the voice-only check. Video: 1411 frames, 2.4 % still, -14.4 LUFS, -3.2 dBFS peak, decode OK, no black, no freeze.
Agent 3 round 6: REJECT (V7: "please" up to the file end, loop step 5.9 dB). Cause: the end boost for the loop (LOOPG) counted on the old voice still ducking it; the new last word is shorter, so effects jumped up. Fix: last line .27 s earlier (word ends 58.3), last words of every sentence marked to their true end, LOOPG 0,4,7. Now end -19.1, start -18.6 dB (step .5). v4: -14.4 LUFS, peak -3.3, 2.3 % still, decode OK.

Booked in Buffer after the owner said "Set the post": v4, Tue Dec 29 2026 17:00 (UTC+2, moved from Dec 30), post 6b2f07fd1190b2fe84cdc86a. Do not change upload/penguin_quetzalcoatlus_v4.mp4 before it is out.
