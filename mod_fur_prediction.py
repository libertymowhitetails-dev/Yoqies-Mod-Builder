"""Experimental installed-weight predictions; never modifies game files."""
import struct, hashlib, json
from functools import lru_cache
from pathlib import Path
from scanner_art import ALIASES
from waypoint_furs import tables, roll_for, rarity_bucket
ROOT=Path(__file__).parent
CAT=json.loads((ROOT/'catalog.json').read_text())
ANIMALS={a['name']:a['variants'] for a in CAT['animals']}
active=None
signature=None
status='Default reference predictions'
def configure(game, force=False):
 global active,signature,status
 p=Path(game)/'dropzone/global/global_animal_types.blo' if game else None
 archive=p.with_suffix('.bl') if p else None
 try:
  sig=tuple((str(q),q.stat().st_mtime_ns,q.stat().st_size) for q in (p,archive) if q and q.exists())
  if (str(game),sig)==signature and not force:return False
  signature=(str(game),sig);active=None; ordered_pool.cache_clear()
  if not sig:
   if not game:active={};status='Game folder unavailable; installed weights unknown'
   else:status='No animal override found; default reference predictions'
   return True
  data=p.read_bytes() if p.is_file() else None
  if archive.is_file():
   from deca.ff_aaf import extract_aaf
   from deca.file import ArchiveFile
   from fur_archive import member
   import io
   raw=archive.read_bytes()
   if raw[:4]==b'AAF\x00' or raw[:12]!=b'\x04\0\0\0SARC\x02\0\0\0':raw=extract_aaf(ArchiveFile(io.BytesIO(raw)))
   off,size=member(raw); embedded=raw[off:off+size]
   if data is not None and embedded!=data:raise ValueError('Archive and loose file disagree')
   data=embedded
  original=(ROOT/'original_animal_types.blo').read_bytes()
  if hashlib.sha256(original).hexdigest()!=CAT['sha256'] or len(data)!=len(original):raise ValueError('Unknown binary layout')
  # Validate the entire binary layout except known numeric mod fields using reference parser.
  from deca.ff_rtpc import rtpc_from_binary
  import io
  from modbuilder.plugins.increase_rare_furs import get_variations_table,get_all_furs
  parsed=rtpc_from_binary(io.BytesIO(data)).root_node
  offsets={f.weight_offset for a in parsed.child_table[0].child_table if (v:=get_variations_table(a)) is not None for f in get_all_furs(v.child_table)}
  if not all(v['offset'] in offsets for vs in ANIMALS.values() for v in vs):raise ValueError('Unrecognized fur offsets')
  active={v['offset']:struct.unpack_from('<I',data,v['offset'])[0] for vs in ANIMALS.values() for v in vs}
  if all(active[v['offset']]==v['weight'] for vs in ANIMALS.values() for v in vs):
   active=None;status='Installed override has default fur weights';return True
  status='Installed-weight predictions (experimental)'
 except Exception as e:
  active={};status='Fur override unresolved: '+str(e)
 return True

def predict(name,seed,gender):
 if active is None:
  from waypoint_furs import describe
  return describe(name,seed,gender)
 if not active or not name or gender not in (1,2) or not isinstance(seed,int):return None,None
 return draw_installed(name,seed,gender)

@lru_cache(maxsize=1024)
def ordered_pool(name,gender):
 vs=ANIMALS.get(ALIASES.get(name,name.lower().replace(' ','_')),[])
 vs=[v for v in vs if not v['great_one'] and int(v['gender']) in (0,gender) and v['weight']>0]
 block=tables().get(name,{}).get(str(gender),{})
 # Preserve the reference draw order only when each original entry maps uniquely.
 pool=vs.copy(); ordered=[]
 def norm(s):return ''.join(c for c in s.lower().removeprefix('animal_visual_variation_') if c.isalnum())
 for label,w in block.get('entries',[]):
  if not w:break
  matches=[v for v in pool if v['weight']==w and norm(v['name'])==norm(label)]
  if not matches:return None,vs
  v=matches[0];pool.remove(v);ordered.append((label,v))
 if pool or not ordered:return None,vs
 return ordered,vs

def draw_installed(name,seed,gender):
 ordered,vs=ordered_pool(name,gender)
 if not ordered:
  # Order-independent result: only report a rarity when every possible positive-weight variant agrees.
  positive=[v for v in vs if active[v['offset']]>0]
  bands={v['rarity'] for v in positive}
  if len(bands)==1:
   band=next(iter(bands));return None,{'2':'rare','3':'very_rare','1':'uncommon','0':'common'}.get(band)
  if bands and bands<= {'2','3'}:return None,'rare_unspecified'
  return None,None
 total=sum(active[v['offset']] for _,v in ordered)
 if not total:return None,None
 roll=roll_for(seed,total); cumulative=0
 for label,v in ordered:
  cumulative+=active[v['offset']]
  if roll<cumulative:return label,{'2':'rare','3':'very_rare'}.get(v['rarity'], 'uncommon' if v['rarity']=='1' else 'common')
 return None,None
