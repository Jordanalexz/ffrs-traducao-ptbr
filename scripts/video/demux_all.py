import sys,os,glob,collections
sys.path.insert(0,os.path.dirname(__file__))
import usm
root=sys.argv[1]; out=sys.argv[2]; tot=0; sigs=collections.Counter()
for f in sorted(glob.glob(root+'/**/*.usm',recursive=True)):
    d=open(f,'rb').read(); rel=os.path.relpath(f,root).replace('\\','/')
    o=os.path.join(out,rel[:-4]+'.ivf'); os.makedirs(os.path.dirname(o),exist_ok=True)
    n=0
    with open(o,'wb') as w:
        for i,sig,typ,p,raw in usm.chunks(d):
            sigs[sig]+=1
            if sig==b'@SFV' and typ==0: w.write(p); n+=1
    tot+=n; print(rel,n)
print('total frames-chunks',tot,sigs)
