import cv2,numpy as np
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))
def tophat(n):
    f=cv2.imread(f'op/frames/f{n+1:04d}.png'); g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)
    o=cv2.morphologyEx(g,cv2.MORPH_OPEN,K); return np.clip(g-o,0,255)
out=[]
for n,(y0,y1,x0,x1) in [(200,(490,630,300,1620)),(490,(480,630,300,1620)),(760,(470,640,300,1620))]:
    t=tophat(n); c=t[y0-20:y1+20,x0:x1]; out.append(cv2.resize(c,None,fx=0.5,fy=0.5))
cv2.imwrite('sheets/templ.png',np.vstack(out).astype(np.uint8))
