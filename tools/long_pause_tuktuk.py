# insert a thinking pause (with soft ticks) after each "สาม สอง หนึ่ง" countdown line
import json,subprocess
B="/home/claude/build"; P=1.8
T=json.load(open(f"{B}/timing.json"))
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=frequency=1500:duration=0.05","-af","afade=t=out:d=0.05,volume=0.25","-ar","44100","-ac","1",f"{B}/tick.wav"],check=True)
for i,c in enumerate(T):
    cds=[k for k,s in enumerate(c["segs"]) if "สาม สอง หนึ่ง" in s[2]]
    src=f"{B}/audio/st{i}.wav"; parts=[]; prev=0.0; shift=0.0; fl=[]; ins=[]
    for k in cds:
        cut=c["segs"][k][1]+0.12
        ins+=["-i",src]; n=len(ins)//2-1
        fl.append(f"[{n}]atrim={prev}:{cut},asetpts=PTS-STARTPTS[p{len(parts)}]"); parts.append(f"[p{len(parts)}]")
        fl.append(f"anullsrc=r=44100:cl=mono,atrim=0:{P}[s{len(parts)}]"); parts.append(f"[s{len(parts)}]")
        prev=cut
    if not cds: continue
    ins+=["-i",src]; n=len(ins)//2-1
    fl.append(f"[{n}]atrim={prev},asetpts=PTS-STARTPTS[p{len(parts)}]"); parts.append(f"[p{len(parts)}]")
    fl.append("".join(parts)+f"concat=n={len(parts)}:v=0:a=1[o]")
    subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",";".join(fl),"-map","[o]","-ar","44100","-ac","1",f"{B}/audio/stp{i}.wav"],check=True)
    sh=0.0
    for k,s in enumerate(c["segs"]):
        s[0]=round(s[0]+sh,2); s[1]=round(s[1]+sh,2)
        if k in cds: s[1]=round(s[1]+P,2); sh+=P
    c["dur"]=round(c["dur"]+sh,2); c["cd"]=cds
    print(i,cds,c["dur"])
for i,c in enumerate(T):
    if "cd" not in c: c["cd"]=[]; subprocess.run(["cp",f"{B}/audio/st{i}.wav",f"{B}/audio/stp{i}.wav"])
json.dump(T,open(f"{B}/timing2.json","w"),ensure_ascii=False,indent=0)
