"""Minimal CRI USM (video-only @SFV) demux."""
import struct,sys
def chunks(d):
    i=0
    while i<len(d)-8:
        sig=d[i:i+4]; size=struct.unpack('>I',d[i+4:i+8])[0]
        off=d[i+9]; pad=struct.unpack('>H',d[i+10:i+12])[0]; typ=d[i+15]&3
        payload=d[i+8+off:i+8+size-pad]
        yield i,sig,typ,payload,d[i:i+8+size]
        i+=8+size
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); out=open(sys.argv[2],'wb'); n=0; types={}
    for i,sig,typ,p,raw in chunks(d):
        types[(sig,typ)]=types.get((sig,typ),0)+1
        if sig==b'@SFV' and typ==0: out.write(p); n+=1
    print(types)
