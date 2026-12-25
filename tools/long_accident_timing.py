# build timing.json + st{i}.wav from per-chapter mp3 voice and the script json
import json,subprocess,re,sys
B="/home/claude/build"; S=json.load(open("/home/claude/aon-clips/tools/long_accident_script.json"))
out=[]
for i,c in enumerate(S):
    mp3=f"{B}/audio/ch{i}.mp3"; wav=f"{B}/audio/st{i}.wav"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",mp3,"-ar","44100","-ac","1",wav],check=True)
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",wav]))
    r=subprocess.run(["ffmpeg","-i",wav,"-af","silencedetect=noise=-32dB:d=0.17","-f","null","-"],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",r)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",r)]
    gaps=[(a+b)/2 for a,b in zip(st,en) if 0.3<(a+b)/2<dur-0.3]
    L=c["lines"]; tot=sum(len(l) for l in L); cum=0; bounds=[0.0]
    for l in L[:-1]:
        cum+=len(l); tgt=cum/tot*dur
        g=min(gaps,key=lambda x:abs(x-tgt)) if gaps else tgt
        if abs(g-tgt)>2.0: g=tgt
        if g<=bounds[-1]+0.4: g=max(tgt,bounds[-1]+0.4)
        bounds.append(g)
    bounds.append(dur)
    segs=[[round(bounds[k]+(0.05 if k else 0.1),2),round(bounds[k+1]-0.02,2),L[k]] for k in range(len(L))]
    out.append({"name":c["name"],"dur":round(dur+0.5,2),"segs":segs})
    print(i,c["name"],round(dur,1),len(gaps),"gaps")
json.dump(out,open(f"{B}/timing.json","w"),ensure_ascii=False)
print("voice total",sum(o["dur"] for o in out))
