import struct
class LA(list): pass   # long array
class IA(list): pass   # int array
class BA(bytes): pass  # byte array
class TL(list):        # typed list
    def __init__(s,et,items): super().__init__(items); s.et=et
def _r(b,i,t):
    if t==1: return struct.unpack_from('>b',b,i)[0],i+1
    if t==2: return struct.unpack_from('>h',b,i)[0],i+2
    if t==3: return struct.unpack_from('>i',b,i)[0],i+4
    if t==4: return struct.unpack_from('>q',b,i)[0],i+8
    if t==5: return struct.unpack_from('>f',b,i)[0],i+4
    if t==6: return struct.unpack_from('>d',b,i)[0],i+8
    if t==7: n=struct.unpack_from('>i',b,i)[0]; return BA(b[i+4:i+4+n]),i+4+n
    if t==8: n=struct.unpack_from('>H',b,i)[0]; return b[i+2:i+2+n].decode('utf8','replace'),i+2+n
    if t==9:
        et=b[i]; n=struct.unpack_from('>i',b,i+1)[0]; i+=5; out=[]
        for _ in range(n): v,i=_r(b,i,et); out.append(v)
        return TL(et,out),i
    if t==10:
        o={}
        while True:
            tt=b[i]; i+=1
            if tt==0: return o,i
            n=struct.unpack_from('>H',b,i)[0]; k=b[i+2:i+2+n].decode('utf8','replace'); i+=2+n
            v,i=_r(b,i,tt); o[k]=(tt,v)
    if t==11: n=struct.unpack_from('>i',b,i)[0]; return IA(struct.unpack_from('>%di'%n,b,i+4)),i+4+4*n
    if t==12: n=struct.unpack_from('>i',b,i)[0]; return LA(struct.unpack_from('>%dq'%n,b,i+4)),i+4+8*n
    raise ValueError(t)
def read(b):
    assert b[0]==10; n=struct.unpack_from('>H',b,1)[0]; v,_=_r(b,3+n,10); return v
def g(c,k,d=None):
    v=c.get(k); return d if v is None else v[1]
def _w(out,t,v):
    if t==1: out+=struct.pack('>b',v)
    elif t==2: out+=struct.pack('>h',v)
    elif t==3: out+=struct.pack('>i',v)
    elif t==4: out+=struct.pack('>q',v)
    elif t==5: out+=struct.pack('>f',v)
    elif t==6: out+=struct.pack('>d',v)
    elif t==7: out+=struct.pack('>i',len(v))+bytes(v)
    elif t==8: e=v.encode('utf8'); out+=struct.pack('>H',len(e))+e
    elif t==9:
        et=v.et if isinstance(v,TL) else (0 if not v else 10)
        out+=struct.pack('>bi',et,len(v))
        for x in v: _w(out,et,x)
    elif t==10:
        for k,(tt,x) in v.items():
            e=k.encode('utf8'); out+=struct.pack('>bH',tt,len(e))+e; _w(out,tt,x)
        out+=b'\0'
    elif t==11: out+=struct.pack('>i%di'%len(v),len(v),*v)
    elif t==12: out+=struct.pack('>i%dq'%len(v),len(v),*v)
def write(c):
    out=bytearray(b'\x0a\x00\x00'); _w(out,10,c); return bytes(out)
