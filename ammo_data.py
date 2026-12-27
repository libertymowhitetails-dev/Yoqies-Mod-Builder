import struct, zipfile, math
from pathlib import Path
FIELDS={'kinetic_energy':(32,'f'),'projectile_penetration':(40,'f'),'projectile_expansion_rate':(48,'f'),'projectiles_per_shot':(60,'B')}
def fields(data):
 u=lambda p:struct.unpack_from('<I',data,p)[0]
 if data[:4]!=b' FDA' or u(8)!=1: raise ValueError('Unsupported ADF')
 p=u(12); base=u(p+8); size=u(p+12); t=u(20)
 if u(p+4)!=0x5bb59511 or u(t+12)!=0x5bb59511 or u(t+36)!=20 or base+size>len(data): raise ValueError('Unexpected schema')
 names=data[u(36)+u(32):].split(b'\0')
 for name,(offset,fmt) in FIELDS.items():
  if name.encode() not in names: raise ValueError('Missing field')
  index={'kinetic_energy':5,'projectile_penetration':7,'projectile_expansion_rate':9,'projectiles_per_shot':12}[name]
  member=t+40+32*index
  if u(member+16)!=offset or u(member+12)!=struct.calcsize(fmt): raise ValueError('Unexpected member layout')
 return {name:(base+offset,fmt,struct.unpack_from('<'+fmt,data,base+offset)[0]) for name,(offset,fmt) in FIELDS.items()}
def patch(data,values):
 out=bytearray(data); fs=fields(data)
 for name,value in values.items():
  pos,fmt,_=fs[name]
  if not math.isfinite(value) or value<0 or (fmt=='B' and (value!=int(value) or not 1<=value<=255)): raise ValueError('Invalid value')
  struct.pack_into('<'+fmt,out,pos,int(value) if fmt=='B' else value)
 return bytes(out)

def classes(data):
 fields(data); u=lambda p:struct.unpack_from('<I',data,p)[0]; p=u(12); b=u(p+8); s=u(p+12); a=u(b); n=u(b+8)
 if n>9 or (n and (a<128 or a+n>s)):raise ValueError('Unexpected class array')
 return tuple(data[b+a:b+a+n]) if n else ()

def patch_classes(data,levels):
 old=classes(data); levels=tuple(sorted(set(levels)))
 if any(x not in range(1,10) for x in levels):raise ValueError('Invalid class')
 if levels==old:return data
 u=lambda p:struct.unpack_from('<I',data,p)[0]; p=u(12); b=u(p+8); s=u(p+12); a=u(b)
 # Preserve existing instance bytes; append aligned array before metadata.
 if b+s>p:raise ValueError('Unexpected ADF layout')
 extra=bytes(levels)+bytes((-len(levels))%8); out=bytearray(data[:b+s]+extra+data[b+s:]); delta=len(extra)
 for i in (12,20,28,36,40):
  if u(i)>=b+s:struct.pack_into('<I',out,i,u(i)+delta)
 struct.pack_into('<I',out,p+delta+12,s+delta)
 struct.pack_into('<I',out,b,s if levels else 0); struct.pack_into('<I',out,b+8,len(levels))
 result=bytes(out)
 if classes(result)!=levels or fields(result)!=fields(data):raise ValueError('Class verification failed')
 return result
