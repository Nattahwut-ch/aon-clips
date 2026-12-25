import json,subprocess,re,sys
B="/home/claude/build"
S=json.load(open("/home/claude/aon-clips/tools/long_ricecooker_script.json"))
def sil(f):
    o=subprocess.run(["ffmpeg","-i",f,"-af","silencedetect=noise=-38dB:d=0.12","-f","null","-"],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",o)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",o)]
    return list(zip(st,en))
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
out=[]
for i,c in enumerate(S):
    f=f"{B}/audio/raw{i}.mp3"; subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f,"-ar","44100","-ac","1",f"{B}/audio/st{i}.wav"],check=True)
    D=dur(f"{B}/audio/st{i}.wav"); s=sil(f"{B}/audio/st{i}.wav")
    start=s[0][1] if s and s[0][0]<0.05 else 0.0
    end=s[-1][0] if s and s[-1][1]>D-0.05 else D
    inner=[(a,b) for a,b in s if a>start+0.3 and b<end-0.3]
    L=c["lines"]; n=len(L); w=[len(x.replace(" ",""))+3 for x in L]; tot=sum(w)
    exp=[]; acc=0
    for k in range(n-1): acc+=w[k]; exp.append(start+(end-start)*acc/tot)
    # DP over silences: line k spans from end of silence p to start of silence j; cost = relative duration error^2 - pause bonus
    m=len(inner); INF=1e18
    T=(end-start-sum(min(0.5,b-a) for a,b in inner)*0.0)/tot
    pts=[(None,start)]+[(a,b) for a,b in inner]   # index 0 = chapter start
    def lc(k,p,j):  # line k from pts[p] end to inner silence j start (or end)
        a0=pts[p][1]; b0=(inner[j][0] if j is not None else end)
        dd=b0-a0; e=w[k]*T*0.93
        if dd<=0.3: return INF
        return ((dd-e)/e)**2*4
    bonus=lambda j: -1.2*min(0.6,inner[j][1]-inner[j][0])
    dp={}; bk={}
    for j in range(m): dp[(0,j)]=lc(0,0,j)+bonus(j)
    for k in range(1,n-1):
        for j in range(m):
            best=INF;bj=None
            for p in range(j):
                v=dp.get((k-1,p),INF)
                if v<INF:
                    cc=v+lc(k,p+1,j)
                    if cc<best: best=cc;bj=p
            if bj is not None: dp[(k,j)]=best+bonus(j); bk[(k,j)]=bj
    fin=min(range(m),key=lambda j:dp.get((n-2,j),INF)+lc(n-1,j+1,None))
    ch=[fin]; j=fin
    for k in range(n-2,0,-1): j=bk[(k,j)]; ch.append(j)
    ch=ch[::-1]
    segs=[]; a=start
    for k in range(n):
        if k<n-1: b=inner[ch[k]][0]; nxt=inner[ch[k]][1]
        else: b=end; nxt=None
        segs.append([round(a,2),round(b,2),L[k]]); a=nxt
    out.append({"name":c["name"],"dur":round(D,2),"segs":segs})
    for k,(a,b,t) in enumerate(segs): print(i,k,a,b,round(b-a,2),round(len(t)/max(.1,b-a),1),t[:30])
json.dump(out,open(f"{B}/timing.json","w"),ensure_ascii=False,indent=0)
# manual fixes after checking line lengths vs pauses
FIX={(0,7):(None,35.27),(0,8):(35.69,None)}
T=json.load(open(f"{B}/timing.json"))
for (i,k),(a,b) in FIX.items():
    if a is not None: T[i]["segs"][k][0]=a
    if b is not None: T[i]["segs"][k][1]=b
json.dump(T,open(f"{B}/timing.json","w"),ensure_ascii=False,indent=0)
