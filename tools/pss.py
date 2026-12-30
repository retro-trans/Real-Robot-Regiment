"""PSS movie demuxer. py -3.11 tools/pss.py -> work/source/mov/<name>.wav + m2v; prints stream layout."""
import sys,struct,pathlib,wave,collections
R=pathlib.Path(__file__).resolve().parent.parent
def packets(b):
    """yield (offset, stream_id, header_len, payload_off, payload_len, pts)"""
    p=0;n=len(b)
    while p+4<=n:
        if b[p:p+3]!=b'\0\0\1': 
            q=b.find(b'\0\0\1',p)
            if q<0:return
            p=q
        i=b[p+3]
        if i==0xBA: p+=14+(b[p+13]&7); continue
        if i==0xB9: return
        if i<0xBB: p+=4; continue
        L=struct.unpack('>H',b[p+4:p+6])[0]
        if i in(0xBB,0xBE,0xBF): yield p,i,6,p+6,L,None
        else:
            h=b[p+8]; pts=None
            if b[p+7]&0x80:
                q=b[p+9:p+14]; pts=((q[0]>>1&7)<<30)|(q[1]<<22)|((q[2]>>1)<<15)|(q[3]<<7)|(q[4]>>1)
            yield p,i,9+h,p+9+h,L-3-h,pts
        p+=6+L
def demux(b):
    s=collections.OrderedDict();pts={}
    for p,i,h,o,l,t in packets(b):
        k=i
        if i==0xBD: k=(0xBD,b[o],b[o+1]); o+=4; l-=4
        s.setdefault(k,bytearray()).extend(b[o:o+l]); 
        if t is not None: pts.setdefault(k,[]).append(t)
    return s,pts
if __name__=='__main__':
    for f in sorted((R/'work/source/disc/MOV').glob('*.PSS')):
        s,pts=demux(f.read_bytes())
        print(f.name,{str(k):(len(v),pts.get(k,[None])[0]) for k,v in s.items()})
        o=R/'work/source/mov'
        for k,v in s.items():
            if k==0xE0:(o/(f.stem+'.m2v')).write_bytes(v)
            if isinstance(k,tuple):
                print('  ',k,bytes(v[:48]).hex(' '))
                if v[:4]==b'SShd':
                    t,rate,ch,il=struct.unpack('<4I',v[8:24]); print('   type',t,rate,ch,hex(il))
                    d=v[40:]
                    if t in(0,1):
                        import numpy as np
                        a=np.frombuffer(bytes(d[:len(d)//(il*ch)*(il*ch)]),'<i2').reshape(-1,ch,il//2).transpose(0,2,1).reshape(-1,ch)
                        w=wave.open(str(o/(f.stem+'.wav')),'wb');w.setparams((ch,2,rate,0,'NONE',''));w.writeframes(a.astype('<i2').tobytes());w.close()
                        print('   sec',len(a)/rate)
