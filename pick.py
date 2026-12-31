import sys,re,json
sys.argv=['check.py',sys.argv[1]]
src=open('check.py').read(); exec(src[:src.index("I=json.loads")]); B=json.loads((V/'b/bank.json').read_text())
def cut(x):
    i=np.flatnonzero(np.abs(x)>.012); return x[i[0]:i[-1]+320]
sys.path.insert(0,'tools/voice'); import build
def clip(k): return cut(pcm(V/'b'/B[k][0]))
gap=np.zeros(240,dtype='f4'); real=np.random.seed
for w in ["십구만","십일만","삼십사만","십일","이십일","칠십일"]:
    for sd in range(8):
        np.random.seed=lambda s,sd=sd: real(sd+100*s)      # 씨앗을 sd부터
        f=Path(f'/tmp/{sd}.mp3'); sec=build.record(w,f); x=cut(pcm(f)); r=[]
        for a,z in ((["합계는"],["원쯤이에요"]),(["@QQQ"],["원어치","삽니다"])):
            o=[]
            for p in a: o+=[clip(p),gap]
            o+=[x,gap]
            for p in z: o+=[clip(p),gap]
            t=hear(np.concatenate(o).astype('f4')); r.append((h(w+'원') in h(t),t))
        print('B 1.',w,sd,sec,r,flush=True)
