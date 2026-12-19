"""Host model only. Run from repo root."""
from pathlib import Path
from itertools import product
import re
table=list(map(int,re.findall(r'\d+',Path('src/lut.h').read_text().split('{')[1])))
assert len(table)==1024
def drive(p,c,k):
    x,y=c*31/255,p*31/255
    i,j=min(int(x),30),min(int(y),30)
    a,b=x-i,y-j
    def row(j):
        return (1-a)*table[32*j+i]+a*table[32*j+i+1]
    t=(1-b)*row(j)+b*row(j+1)
    r=c+k*(t-c)
    return min(255,max(c,r)) if c>p else max(0,min(c,r)) if c<p else c
for p,c,k in product(range(256),range(256),(0,1,1.15)):
    r=drive(p,c,k)
    assert 0<=r<=255 and (r-c)*(c-p)>=0
    if p==c or not k: assert r==c
for d in (1,2,4,8,32,64):
    print('fall',d,'max extra drive, prev',max((round(p-d-drive(p,p-d,1.15),2),p) for p in range(d,256)))
def step(prev,c):
    if prev is None: return c,True
    return c,abs(drive(prev,c,1 if c>prev else 1.15)-c)>=.5
assert step(64,160)[1] and not step(160,160)[1]
for seq in product((64,128,160),repeat=8):
    prev=None
    for c in seq: prev,request=step(prev,c)
    if request: assert not step(prev,c)[1]
# One isolated transition after a long idle. The old query may be clean.
def simulate(version,delay,isolated):
    pending=[]
    still=1
    history=[]
    last=-1
    need=False
    for frame in range(100):
        for ready,tag,changed in pending[:]:
            if ready>frame: continue
            pending.remove((ready,tag,changed))
            if changed: still=0
            elif version=="upstream" or tag>=last:
                still+=1
                need=False
        changed=isolated and frame==0
        if len(pending)<2: pending.append((frame+1+delay,frame,changed))
        if version=="fork":
            last=frame
            need=True
        history.append(changed)
        if version=="lab":
            if not changed: break
        elif not need and still>=1: break
    return history
for delay in range(3):
    assert simulate("upstream",delay,True)==[True]
    assert len(simulate("fork",delay,False))==100
    assert simulate("lab",delay,True)==[True,False]
    assert simulate("lab",delay,False)==[False]
print("PASS 196608 channel cases, 6561 sequences. Fork static model requests 100/100.")
