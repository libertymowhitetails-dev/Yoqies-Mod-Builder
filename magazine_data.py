"""COTW RTPC equipment catalog; only validated primary capacity properties."""
import struct
from pathlib import Path
REL='settings/hp_settings/equipment_data.bin'
def catalog(b):
 if b[:8]!=b'RTPC\x02\0\0\0': raise ValueError('Unsupported equipment format')
 result={}; seen=set()
 def string(p): return b[p:b.index(b'\0',p)].decode('utf-8')
 def walk(p):
  if p in seen: raise ValueError('Repeated RTPC node')
  seen.add(p); h,d,np,nc=struct.unpack_from('<IIHH',b,p)
  props=[(*struct.unpack_from('<IIB',b,d+9*i),d+9*i+4) for i in range(np)]
  c=(d+9*np+3)&~3; kids=[walk(c+12*i) for i in range(nc)]
  a={x[0]:x for x in props}
  if 3541743236 in a and 588564970 in a and a[3541743236][2]==a[588564970][2]==3:
   key=string(a[3541743236][1]); name=string(a[588564970][1])
   if key.startswith('equipment_weapon_') and len(kids)>1 and kids[1][0]==0xea1e8551:
    matches=[x for x in kids[1][1] if x[0]==0xd7dad98a and x[2]==1]
    if len(matches)==1 and 1<=matches[0][1]<=255:
     if key in result: raise ValueError('Duplicate weapon')
     result[key]=(name,matches[0][1],matches[0][3])
  return h,props,kids
 walk(8); return result

def patch(b,edits):
 rows=catalog(b); out=bytearray(b)
 for k,v in edits.items():
  if type(v)!=int or not 1<=v<=255: raise ValueError('Capacity outside experimental range')
  struct.pack_into('<I',out,rows[k][2],v)
 expected={k:(n,edits.get(k,v),p) for k,(n,v,p) in rows.items()}
 if catalog(out)!=expected: raise ValueError('Capacity verification failed')
 return bytes(out)
