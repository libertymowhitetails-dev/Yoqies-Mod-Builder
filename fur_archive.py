"""Same-size replacement of the verified global SARC member; external entries stay intact."""
import struct, hashlib
from pathlib import Path
from engine import patch, safe_edits
ROOT=Path(__file__).resolve().parent
MEMBER='global/global_animal_types.blo'
ARCHIVE='global/global_animal_types.bl'
def member(data):
 if data[:12]!=b'\x04\0\0\0SARC\x02\0\0\0':raise ValueError('Unsupported global archive')
 end=16+struct.unpack_from('<I',data,12)[0];p=16;matches=[]
 if end>len(data):raise ValueError('Invalid archive directory')
 while p<end:
  if not any(data[p:end]):break
  n=struct.unpack_from('<I',data,p)[0];q=p+4+n
  if not n or q+8>end:raise ValueError('Invalid archive directory entry')
  name=data[p+4:q].rstrip(b'\0').decode();off,size=struct.unpack_from('<II',data,q)
  if off and (off<end or off+size>len(data)):raise ValueError('Invalid member extent')
  if name==MEMBER:matches.append((off,size))
  p=q+8
 if len(matches)!=1 or not matches[0][0]:raise ValueError('Missing unique embedded animal data')
 return matches[0]
def payload(original,edits, embedded=True):
 if not edits:return {}
 modified=patch(original,safe_edits(edits))
 if not embedded:return {MEMBER:modified}
 archive=(ROOT/'original_animal_types.bl').read_bytes();off,size=member(archive)
 if size!=len(original) or archive[off:off+size]!=original:raise ValueError('Archive and indexed original mismatch')
 result=archive[:off]+modified+archive[off+size:]
 assert member(result)==(off,size) and result[off:off+size]==modified
 return {MEMBER:modified,ARCHIVE:result}
