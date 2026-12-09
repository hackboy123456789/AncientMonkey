"""Synthesize each narration line with Piper, build voice.wav + timeline.json.
Usage: python3 make_voice.py [voice_model_name]
"""
import json, sys, wave, os
import numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines import LINES

model = sys.argv[1] if len(sys.argv) > 1 else "en_GB-alan-medium"
voice = PiperVoice.load(os.path.join(HERE, "voice/models", model + ".onnx"))
SR = voice.config.sample_rate
cfg = SynthesisConfig(length_scale=1.15, noise_scale=0.6, noise_w_scale=0.7)  # a bit slower, deadpan

LEAD = 0.5  # silence at the very start
out = [np.zeros(int(LEAD * SR), np.int16)]
t = LEAD
timeline = []
for i, (shot, text, pause) in enumerate(LINES):
    start = t
    if text:
        chunks = list(voice.synthesize(text, syn_config=cfg))
        audio = np.concatenate([c.audio_int16_array for c in chunks])
        # trim leading/trailing near-silence
        nz = np.where(np.abs(audio) > 300)[0]
        if len(nz):
            audio = audio[max(nz[0] - int(.02 * SR), 0): nz[-1] + int(.05 * SR)]
        out.append(audio)
        t += len(audio) / SR
    speech_end = t
    out.append(np.zeros(int(pause * SR), np.int16))
    t += pause
    timeline.append(dict(i=i, shot=shot, text=text, start=round(start, 3),
                         speech_end=round(speech_end, 3), end=round(t, 3)))

audio = np.concatenate(out)
with wave.open(os.path.join(HERE, "voice/voice.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(audio.tobytes())

# group lines into shots (consecutive same id)
shots = []
for ln in timeline:
    if shots and shots[-1]["id"] == ln["shot"]:
        shots[-1]["end"] = ln["end"]; shots[-1]["lines"].append(ln)
    else:
        shots.append(dict(id=ln["shot"], start=ln["start"] if not shots else shots[-1]["end"],
                          end=ln["end"], lines=[ln]))
shots[0]["start"] = 0.0
json.dump(dict(duration=round(t, 3), sr=SR, lines=timeline, shots=shots),
          open(os.path.join(HERE, "timeline.json"), "w"), indent=1)
print(f"voice.wav {t:.1f}s, {len(shots)} shots")
