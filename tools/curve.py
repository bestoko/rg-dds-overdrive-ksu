"""Brightness-over-time curves for each band of the test pattern, from slow-motion video.

    python3 tools/curve.py strip.raw curves.json

strip.raw is raw 8-bit greyscale frames, W x H pixels each, cropped so the pattern's bands
run down the strip. Set W, H and the row range of each band below to suit your crop.
"""
import sys
W,H=40,460; b=open(sys.argv[1],'rb').read(); n=len(b)//(W*H)
bands={'bw':(10,90),'g25_63':(145,225),'g50_75':(285,360),'ref':(410,440)}
def lin(v): return (v/255.0)**2.2   # approx undo camera gamma
cur={k:[] for k in bands}
for f in range(n):
    fr=b[f*W*H:(f+1)*W*H]
    for k,(y0,y1) in bands.items():
        s=0;c=0
        for y in range(y0,y1,2):
            row=fr[y*W:(y+1)*W]; s+=sum(row); c+=W
        cur[k].append(s/c)
print('frames',n)
for k in bands: print(k,'min %.1f max %.1f'%(min(cur[k]),max(cur[k])))
print('frame  bw  g25_63  g50_75  ref')
for f in range(0,n,4): print(f, *('%.0f'%cur[k][f] for k in bands))
import json; json.dump(cur,open(sys.argv[2],'w'))
