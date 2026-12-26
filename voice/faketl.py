# rough timeline from the text only (until the real voice is joined)
import sys, json, re, math; sys.path.insert(0, 'voice'); from fitcheck import S
L, t = [], .42
for i, (s, v) in enumerate(S.items()):
    st = t; ws = []
    for r in v:
        q = r[0].split(); n = len(r[0]) / 14.5 + .25; z = 0; T = sum(len(a) + 1.5 for a in q)
        for a in q: ws.append([re.sub(r"[^\w'-]", '', a), round(t + z / T * n, 3), round(t + (z + len(a) + 1.5) / T * n, 3)]); z += len(a) + 1.5
        end = t + n; t = end + r[4]
    L.append(dict(i=i, shot=s, text=" ".join(r[0] for r in v), start=round(st, 3), speech_end=round(end, 3), end=round(t, 3), words=ws))
json.dump(dict(duration=math.ceil((end + 1.5) * 24) / 24, sr=24000, lines=L, shots=[]), open('timeline.json', 'w'), indent=1); print(end + 1.5)
