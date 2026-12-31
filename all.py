import json,sys,subprocess,difflib,re,random
import numpy as np
from pathlib import Path
sys.path.insert(0,'tools/voice'); import speech
from faster_whisper import WhisperModel
V=Path(sys.argv[1]); m=WhisperModel('small',device='cpu',compute_type='int8'); big=[]
def pcm(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True,check=True).stdout,dtype='<f4')
def hear(x): return ' '.join(s.text.strip() for s in m.transcribe(x,language='ko',beam_size=5,condition_on_previous_text=False)[0])
h=lambda t: re.sub(r'[^가-힣]','',speech.say(t))
sim=lambda a,b: difflib.SequenceMatcher(None,h(a),h(b),autojunk=False).ratio()
B=json.loads((V/'b/bank.json').read_text())
def cut(x):
    i=np.flatnonzero(np.abs(x)>.012); return x[i[0]:i[-1]+320]
def join(parts):
    o=[]
    for p in parts: o+=[cut(pcm(V/'b'/B[p][0])), np.zeros(int(16000*(.28 if re.search(r'요$|, $',p) else .015)))]
    return np.concatenate(o).astype(np.float32)
s1=speech.sino; g=speech.group; D=speech.DIGIT; C=[]
for w in ["십구만","십일만","삼십사만","십일","이십일","칠십일"]: C.append([["@QQQ"],[w],["원어치","삽니다"]]); C.append([["합계는"],["백" if w[-1]=='만' else "이천",w],["원쯤이에요"]])
for n in range(100): C.append([["종가는"],[s1(n)+" 점","오"],["달러예요"]])
for n in range(1,61): C.append([["@QQQ"],[f"{n}종목"],["모두 팝니다"]])
for n in range(1,100): C.append([["@QQQ"],[g(n)] if n>1 else ["일"],["원어치","삽니다"]])
for n in range(1,10): C.append([["전날보다","영 점"],[D[n]+" 퍼센트"],["내렸어요"]])
for n in range(1,21): C.append([["걸린 주문이"],[f"{n}건"],["있어요"]])
C=[c for c in C if all(p in B for q in c for p in q)]; print('B 0. 모두',len(C)); n=0
def ok(c,t): return h(' '.join(c[1])) in h(t)
for c in C:
    x=join(sum(c,[])); t=hear(x)
    if ok(c,t): continue
    if not big: big.append(WhisperModel('medium',device='cpu',compute_type='int8'))
    m0,m=m,big[0]; t2=hear(x); m=m0
    if not ok(c,t2): n+=1; print('B 0.',' '.join(sum(c,[])),'|',t,'|',t2,flush=True)
print('B 0. 다르게 들린 것',n)
