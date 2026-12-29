from asset_store import AssetArchive
"""Experimental reserve placement limits; preserve zero (unavailable) entries."""
import struct, zipfile
from pathlib import Path
ASSETS=Path(__file__).with_name('deployable_assets.zip')
def records(b):
 if b[:8]!=b'RTPC\x02\0\0\0': raise ValueError('Unsupported reserve format')
 out={}
 def walk(p):
  h,d,np,nc=struct.unpack_from('<IIHH',b,p)
  a={k:(v,t,d+9*i+4) for i in range(np) for k,v,t in [struct.unpack_from('<IIB',b,d+9*i)]}
  if 0x8fff70ce in a and 0x74dad31a in a:
   v,t,_=a[0x74dad31a]; limit,lt,offset=a[0x8fff70ce]
   if t!=3 or lt!=1:raise ValueError('Unexpected placement property')
   key=b[v:b.index(b'\0',v)].decode();
   if key in out:raise ValueError('Duplicate placement group')
   out[key]=(limit,offset)
  for i in range(nc):walk(((d+9*np+3)&~3)+12*i)
 walk(8);return out
def originals():
 with AssetArchive(ASSETS) as z:return {n:z.read(n) for n in z.namelist()}
def payload(edits):
 edits=dict(edits)
 if "decoys" in edits:
  value=edits.pop("decoys")
  for b in originals().values():
   for k in records(b):
    if "decoy" in k: edits[k]=value
 result={}
 for path,b in originals().items():
  rows=records(b); out=bytearray(b)
  for key,(base,offset) in rows.items():
   if key in edits and base:
    v=edits[key]
    if type(v)!=int or not 1<=v<=200:raise ValueError('Limit outside experimental range')
    struct.pack_into('<I',out,offset,v)
  expected={k:(edits.get(k,v) if v else v,p) for k,(v,p) in rows.items()}
  if records(out)!=expected:raise ValueError('Placement verification failed')
  if out!=b:result[path]=bytes(out)
 return result
