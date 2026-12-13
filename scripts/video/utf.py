"""CRI @UTF table reader returning values with absolute offsets (for in-place patching)."""
import struct
TY={0:('>B',1),1:('>b',1),2:('>H',2),3:('>h',2),4:('>I',4),5:('>i',4),6:('>Q',8),7:('>q',8),8:('>f',4),9:('>d',8)}
def parse(buf,base):
    assert buf[base:base+4]==b'@UTF'
    b=base+8
    _,rows_off,str_off,data_off,name_off,ncol,rowlen,nrows=struct.unpack('>HHIIIHHI',buf[b:b+24])
    def cstr(o):
        s=b+str_off+o; e=buf.index(b'\0',s); return buf[s:e].decode('utf-8','replace')
    p=b+24; cols=[]
    for _ in range(ncol):
        fl=buf[p]; nm=struct.unpack('>I',buf[p+1:p+5])[0]; p+=5
        st=fl&0xf0; t=fl&0x0f; c={'name':cstr(nm),'st':st,'t':t}
        if st in (0x30,0x70):
            v,sz=val(buf,p,t,cstr,b,data_off); c['const']=(v,p); p+=sz
        cols.append(c)
    rows=[]
    for r in range(nrows):
        q=b+rows_off+r*rowlen; row={}
        for c in cols:
            if c['st']==0x50:
                v,sz=val(buf,q,c['t'],cstr,b,data_off); row[c['name']]=(v,q,c['t']); q+=sz
            elif 'const' in c: row[c['name']]=(c['const'][0],c['const'][1],c['t'])
            else: row[c['name']]=(None,None,c['t'])
        rows.append(row)
    return cstr(name_off),rows
def val(buf,p,t,cstr,b,data_off):
    if t in TY:
        f,sz=TY[t]; return struct.unpack(f,buf[p:p+sz])[0],sz
    if t==0xA: return cstr(struct.unpack('>I',buf[p:p+4])[0]),4
    if t==0xB:
        o,n=struct.unpack('>II',buf[p:p+8]); return ('data',b+data_off+o,n),8
    raise ValueError(t)
def patch(buf,entry,newv):
    v,off,t=entry; f,sz=TY[t]; buf[off:off+sz]=struct.pack(f,newv)
