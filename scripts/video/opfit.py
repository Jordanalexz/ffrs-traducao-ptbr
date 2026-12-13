import cv2,numpy as np,json
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))
def gray(n): return cv2.cvtColor(cv2.imread(f'op/frames/f{n+1:04d}.png'),cv2.COLOR_BGR2GRAY).astype(np.float32)
def th(g): return np.clip(g-cv2.morphologyEx(g,cv2.MORPH_OPEN,K),0,255)
CARDS={1:dict(ref=200,box=(490,630,330,1600),rng=(30,415)),
       2:dict(ref=490,box=(480,630,330,1600),rng=(445,640)),
       3:dict(ref=760,box=(470,640,420,1500),rng=(641,806))}
res={}
for c,d in CARDS.items():
    y0,y1,x0,x1=d['box']; T=th(gray(d['ref']))[y0:y1,x0:x1].copy(); T[T<30]=0
    # drop blobs that are not on text rows: keep components with height<45
    nb,lab,st,_=cv2.connectedComponentsWithStats((T>0).astype(np.uint8))
    for i in range(1,nb):
        if st[i,3]>48 or st[i,2]>120: T[lab==i]=0
    np.save(f'op/T{c}.npy',T); d['T']=T
    H,W=T.shape; cy,cx=H/2,W/2
    for n in range(*d['rng']):
        img=th(gray(n)); best=None
        for s in np.arange(0.86,1.16,0.004):
            Ts=cv2.resize(T,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR)
            h,w=Ts.shape; oy=int(y0+H/2-h/2); ox=int(x0+W/2-w/2)
            R=img[oy-12:oy+h+12, ox-16:ox+w+16]
            if R.shape[0]<h or R.shape[1]<w: continue
            m=cv2.matchTemplate(R,Ts,cv2.TM_CCORR_NORMED); _,mv,_,ml=cv2.minMaxLoc(m)
            if best is None or mv>best[0]: best=(mv,float(s),ox-16+ml[0]+w/2,oy-12+ml[1]+h/2)
        res[n]=dict(card=c,score=best[0],s=best[1],cx=best[2],cy=best[3],bright=float(np.percentile(img[y0:y1,x0:x1],99.7)))
        if n%15==0: print(n,c,{k:round(v,3) for k,v in res[n].items()})
json.dump(res,open('op/fit.json','w'))
