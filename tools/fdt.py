"""Print properties from every device tree blob inside an image (dtbo, boot, ...).

    python3 tools/fdt.py dtbo.img [regex]

Only properties whose path or name matches the regex are printed, for example
    python3 tools/fdt.py dtbo.img "nv3051f.*on-command"
"""
import sys, struct, re
def parse_fdt(b, off=0):
    magic,total,o_struct,o_str,_,ver,_,_,sz_str,sz_struct = struct.unpack_from('>10I', b, off)
    assert magic==0xd00dfeed
    s=off+o_struct; strs=off+o_str; path=[]; out=[]
    while True:
        tok,=struct.unpack_from('>I',b,s); s+=4
        if tok==1:
            e=b.index(b'\0',s); path.append(b[s:e].decode('latin1')); s=(e+4)&~3
        elif tok==2: path.pop()
        elif tok==3:
            ln,no=struct.unpack_from('>II',b,s); s+=8
            ne=b.index(b'\0',strs+no); out.append(('/'.join(path), b[strs+no:ne].decode(), b[s:s+ln])); s=(s+ln+3)&~3
        elif tok==4: continue
        elif tok==9: break
    return out, total
def find_fdts(b):
    i=0
    while True:
        i=b.find(b'\xd0\x0d\xfe\xed',i)
        if i<0: return
        try:
            total,=struct.unpack_from('>I',b,i+4)
            if 0x100<total<=len(b)-i:
                props,_=parse_fdt(b,i); yield i,total,props; i+=total; continue
        except Exception: pass
        i+=4
def show(v):
    if v and v[-1:]==b'\0' and all(32<=c<127 or c==0 for c in v) : return repr(v[:-1].replace(b'\0',b'|').decode())
    return v.hex(' ') if len(v)<=4096 else v[:4096].hex(' ')+'...'
if __name__=='__main__':
    b=open(sys.argv[1],'rb').read(); pat=re.compile(sys.argv[2]) if len(sys.argv)>2 else None
    for n,(off,total,props) in enumerate(find_fdts(b)):
        nodes={p for p,_,_ in props}
        print(f'### fdt#{n} off={off:#x} size={total} nodes={len(nodes)}')
        for p,k,v in props:
            if pat and pat.search(p+' '+k): print(f'{p} :: {k} = {show(v)}')
