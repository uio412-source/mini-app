import json,sys,subprocess,difflib,re,random
import numpy as np
from pathlib import Path
sys.path.insert(0,'tools/voice'); import speech
from faster_whisper import WhisperModel
V=Path(sys.argv[1]); m=WhisperModel('medium',device='cpu',compute_type='int8')
def pcm(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True,check=True).stdout,dtype='<f4')
def hear(x): return ' '.join(s.text.strip() for s in m.transcribe(x,language='ko',beam_size=5,condition_on_previous_text=False)[0])
h=lambda t: re.sub(r'[^가-힣]','',speech.say(t))
sim=lambda a,b: difflib.SequenceMatcher(None,h(a),h(b),autojunk=False).ratio()
I=json.loads((V/'index.json').read_text())['clips']; tot=[]
for k,(f,sec,text) in list(I.items())[:1]:
    t=hear(pcm(V/'d'/f)); s=sim(text,t); tot.append(s); print(f'D {s:.2f} {sec}s {k}\n   글: {text[:150]}\n   들림: {t[:170]}')
print('하루치 평균',sum(tot)/len(tot),'최저',min(tot))
B=json.loads((V/'b/bank.json').read_text())
def cut(x):
    i=np.flatnonzero(np.abs(x)> .004); return x[i[0]:i[-1]+480]
def join(parts):
    o=[]
    for p in parts:
        if p not in B: print('   없음',p); continue
        o+= [cut(pcm(V/'b'/B[p][0])), np.zeros(int(16000*(.3 if re.search(r'[요다]$|, $',p) else .12 if p[0]=='@' else .015)))]
    return np.concatenate(o).astype(np.float32)
bad=0
for parts in json.load(open('cases.json')):
    t=hear(join(parts)); want=' '.join(p.replace('@','') for p in parts)
    if h(want)!=h(t): bad+=1; print(f'B 0. 글: {want} | 들림: {t}')
print('B 0. 다르게 들린 것',bad)
