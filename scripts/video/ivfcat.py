import sys,struct
out=sys.argv[1]; hdr=None; frames=[]
for f in sys.argv[2:]:
    b=open(f,'rb').read(); hdr=hdr or bytearray(b[:32]); p=32
    while p<len(b):
        n,_=struct.unpack('<IQ',b[p:p+12]); frames.append(b[p+12:p+12+n]); p+=12+n
hdr[24:28]=struct.pack('<I',len(frames))
with open(out,'wb') as w:
    w.write(hdr)
    for i,fr in enumerate(frames): w.write(struct.pack('<IQ',len(fr),i)+fr)
print(len(frames),'frames')
