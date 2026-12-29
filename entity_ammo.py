from asset_store import AssetArchive
import struct, zipfile
from pathlib import Path
ASSETS=Path(__file__).with_name('ammo_entities.zip')
def entries(data):
 if data[:12]!=b'\x04\0\0\0SARC\x02\0\0\0': raise ValueError('Unsupported entity archive')
 end=16+struct.unpack_from('<I',data,12)[0]; p=16; out=[]
 while p<end:
  if not any(data[p:end]): p=end; break
  n=struct.unpack_from('<I',data,p)[0]; q=p+4+n
  if not n or q+8>end: raise ValueError('Invalid entity directory')
  name=data[p+4:q].rstrip(b'\0').decode(); off,size=struct.unpack_from('<II',data,q)
  if off<end or off+size>len(data): raise ValueError('Invalid entity member')
  out.append((name,q,off,size)); p=q+8
 if p!=end: raise ValueError('Invalid directory end')
 return out

def rebuild(data,name,original,modified):
 es=entries(data); matches=[x for x in es if x[0]==name]
 if len(matches)!=1: raise ValueError('Missing unique embedded tuning')
 _,q,off,size=matches[0]
 if data[off:off+size]!=original: raise ValueError('Embedded original mismatch')
 # Shift subsequent members by a multiple of eight, preserving existing padding.
 delta=len(modified)-size; shift=((delta+7)//8)*8
 if shift<0: raise ValueError('Unexpected shrinking tuning')
 out=bytearray(data[:off]+modified+bytes(shift-delta)+data[off+size:])
 for nm,pos,start,length in es:
  if nm==name: struct.pack_into('<I',out,pos+4,len(modified))
  elif start>=off+size: struct.pack_into('<I',out,pos,start+shift)
  elif start+length>off: raise ValueError('Overlapping entity members')
 result=bytes(out); after=entries(result)
 for (nm,_,start,length),(nm2,_,s,l) in zip(es,after):
  if nm!=nm2 or result[s:s+l]!=(modified if nm==name else data[start:start+length]): raise ValueError('Entity verification failed')
 return result

def payload(edits,originals):
 out=dict(edits)
 with AssetArchive(ASSETS) as z:
  for name,b in edits.items():
   entity=name.rsplit('.',1)[0]+'.ee'; out[entity]=rebuild(z.read(entity),name,originals[name],b)
 return out
