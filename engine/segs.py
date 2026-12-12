import subprocess, numpy as np, sys
SR=48000
def load(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def segs(a,th=-38):
    hop=int(0.005*SR); n=len(a)//hop
    e=np.sqrt(np.mean(a[:n*hop].reshape(n,hop)**2,axis=1)+1e-12)
    db=20*np.log10(e+1e-9)
    act=db>th
    out=[];i=0
    while i<n:
        if act[i]:
            j=i
            while j<n and act[j]: j+=1
            out.append((i*hop/SR,(j-1)*hop/SR,float(db[i:j].max())))
            i=j
        else: i+=1
    # merge gaps < 60ms
    m=[]
    for s in out:
        if m and s[0]-m[-1][1]<0.06: m[-1]=(m[-1][0],s[1],max(m[-1][2],s[2]))
        else: m.append(list(s))
    return m
for p in sys.argv[1:]:
    a=load(p)
    print(p,"dur",round(len(a)/SR,3))
    for s,e,db in segs(a): print("   %6.2f - %6.2f  (%5.2f)  peak %5.1f dB"%(s,e,e-s,db))
