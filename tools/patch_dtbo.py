"""Change register values in a panel's start-up sequence inside a dtbo image, in place.

    python3 tools/patch_dtbo.py <stock dtbo> <output> <panel node> <reg:old:new> ...

Values are hex. The edit is refused unless each register currently holds <old>. This is
what made the drive-voltage test images described in docs/findings.md, for example
    python3 tools/patch_dtbo.py dtbo_b.img test.img qcom,mdss_dsi_nv3051f_720p_video 37:9c:bc 38:a7:c7
That experiment made no difference to response time. Flashing a dtbo is at your own risk.
"""
import sys, struct, hashlib
src, dst, node, *pairs = sys.argv[1:]
edits = {}
for pr in pairs:                       # reg:old:new (hex)
    r,o,n = (int(x,16) for x in pr.split(':')); edits[r]=(o,n)
b = bytearray(open(src,'rb').read()); orig = bytes(b)
def props(b, off):
    magic,total,o_struct,o_str = struct.unpack_from('>4I', b, off)
    s=off+o_struct; strs=off+o_str; path=[]
    while True:
        tok,=struct.unpack_from('>I',b,s); s+=4
        if tok==1:
            e=b.index(b'\0',s); path.append(bytes(b[s:e]).decode('latin1')); s=(e+4)&~3
        elif tok==2: path.pop()
        elif tok==3:
            ln,no=struct.unpack_from('>II',b,s); s+=8
            ne=b.index(b'\0',strs+no); yield '/'.join(path), bytes(b[strs+no:ne]).decode(), s, ln; s=(s+ln+3)&~3
        elif tok==9: return
i=0; nf=0; total_edits=0
while True:
    i=orig.find(b'\xd0\x0d\xfe\xed',i)
    if i<0: break
    try:
        total,=struct.unpack_from('>I',orig,i+4)
        if not (0x100<total<=len(orig)-i): raise ValueError
        pl=list(props(orig,i))
    except Exception:
        i+=4; continue
    for p,k,o,ln in pl:
        if p.endswith('/'+node+'/qcom,mdss-dsi-display-timings/timing@0') and k=='qcom,mdss-dsi-on-command':
            j=o; page=None; done=set()
            while j<o+ln:
                plen=(orig[j+5]<<8)|orig[j+6]; reg=orig[j+7]; val=orig[j+8] if plen>1 else None
                if reg==0xff and val in (0,1,2,3) and plen==2: page=val
                elif page==1 and reg in edits and plen==2:
                    old,new=edits[reg]; assert val==old, (hex(reg),hex(val))
                    b[j+8]=new; done.add(reg); total_edits+=1
                j+=7+plen
            assert done==set(edits), (i, done)
            nf+=1
    i+=total
open(dst,'wb').write(b)
diff=[k for k in range(len(orig)) if orig[k]!=b[k]]
print('fdts patched',nf,'byte edits',total_edits,'differing bytes',len(diff),'size same',len(orig)==len(b))
print('sha256 src',hashlib.sha256(orig).hexdigest()); print('sha256 dst',hashlib.sha256(b).hexdigest())
for k in diff[:6]: print(hex(k), orig[k-8:k+1].hex(' '), '->', bytes(b[k-8:k+1]).hex(' '))
