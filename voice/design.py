# design.py <seed> <name> [text file]: brand new narrator voices from a written description (Qwen3-TTS VoiceDesign, Apache-2.0). No reference audio is used.
import sys, time, torch, soundfile as sf; torch.set_num_threads(4)
from qwen_tts import Qwen3TTSModel
T = "This penguin is dressed for first class. One problem... he can't fly. And somebody is eating the ice. That's a mosasaur. As long as a bus. So he has to become the biggest thing that ever flew. Before he runs out of ice."
D = dict(
 A="Young American man, mid twenties, natural speaking voice, medium pitch, clear and slightly bright tone. Casual YouTube storyteller telling a funny animal story to a friend: relaxed pace, lively ups and downs, dry humour, leans on the funny words, small natural pauses. Not a radio announcer.",
 B="A friendly American guy in his late twenties with a warm, light baritone. Chatty and amused, talks like he is explaining something ridiculous with a straight face. Natural conversational rhythm, expressive intonation, clean close microphone sound.",
 C="Energetic young American male narrator for comedy animal shorts. Medium pitch, crisp and youthful, playful and curious, strong expressive intonation, unhurried pace with clear pauses between jokes.",
 E="American man, about 25, light tenor-baritone voice with a pitch a little above average (around 150 Hz). Bright, crisp, close-microphone sound. Casual YouTube storyteller, amused and lively, big natural ups and downs, steady loudness, quick clear words with short pauses between sentences.",
 F="Young adult male narrator, neutral American accent, slightly higher than average male pitch, bright present tone. Sounds like a funny friend explaining an absurd plan: upbeat, curious, deadpan on the punchlines, expressive melody, even volume, conversational pace.",
 G="Male in his twenties, American, clear bright mid-pitched voice. Fun educational comedy narration, playful and confident, every sentence with a strong melody, steady energy and volume from start to end, no whisper, no deep movie-trailer sound.")
if __name__ == '__main__':
    t = time.time(); m = Qwen3TTSModel.from_pretrained(__import__('glob').glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-VoiceDesign/snapshots/*/')[0], device_map='cpu', dtype=torch.bfloat16); print('loaded', round(time.time() - t), flush=True)
    for k in sys.argv[2:]:
        t = time.time(); torch.manual_seed(int(sys.argv[1])); w, sr = m.generate_voice_design(text=T, language='English', instruct=D[k]); sf.write(f'voice/Q/{k}{sys.argv[1]}.wav', w[0], sr); print(k, sr, 'sound s', round(len(w[0]) / sr, 1), 'took', round(time.time() - t), flush=True)
