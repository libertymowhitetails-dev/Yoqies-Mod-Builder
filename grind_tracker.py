"""Read-only harvest journal tracker. Unknown identities are never guessed."""
import json, hashlib, time
from collections import Counter
from detection import CONFIG, detect
from harvest_reader.harvest import read_harvests

def canonical(name):
 return {'graywolf':'greywolf','ringneckedpheasant':'pheasant','himalayantahr':'tahr','scimitarhornedoryx':'scimitarhornedoryx'}.get(''.join(c for c in name.lower() if c.isalnum()), ''.join(c for c in name.lower() if c.isalnum()))

def fingerprint(h):
 return hashlib.sha256(repr((h.species_hash,h.score,h.variation_hash,h.timestamp)).encode()).hexdigest()

class Tracker:
 def __init__(self):
  self.path=CONFIG.with_name('grind_tracker.json'); self.session=Counter()
  try: self.data=json.loads(self.path.read_text())
  except FileNotFoundError: self.data={}
  self.started=time.monotonic(); self.profile=None; self.message='Waiting for save'; self.active=set(); self.last_stamp=None
 def persist(self):
  self.path.parent.mkdir(parents=True,exist_ok=True); tmp=self.path.with_suffix('.tmp'); tmp.write_text(json.dumps(self.data)); tmp.replace(self.path)
 def poll(self):
  folder,_,_=detect()
  if not folder or not (folder/'hunting_log_adf').is_file(): self.message='Waiting for hunting_log_adf'; return False
  key=str(folder.resolve()); stamp=(key,(folder/'hunting_log_adf').stat().st_mtime_ns,(folder/'hunting_log_adf').stat().st_size)
  if stamp==self.last_stamp: return True
  rows=read_harvests(folder);  p=self.data.setdefault(key,{'seen':{},'counts':{},'active':[],'initialized':False})
  if self.profile!=key: self.session.clear(); self.profile=key
  self.active=set(p['active']); observed=Counter(); changed=False; unknown=0
  if 'great_ones' not in p: p['great_ones']={}; changed=True
  if 'unresolved' not in p: p['unresolved']={}; changed=True
  if 'lifetime' not in p:
   p['lifetime']={}; p['grind']=dict(p['counts']); p['lifetime_seen']={}; p['historical_imported']=False
   for n,v in p['counts'].items(): p['lifetime'][canonical(n)]=v
   # Existing v72 counts cannot be matched to individual journal entries.
   # Mark previously seen entries to avoid counting them again until explicit import.
   p['legacy_counts']=dict(p['lifetime']); changed=True
  for h in rows:
   if not h.species: continue
   f=fingerprint(h); observed[f]+=1
   if observed[f]>p['seen'].get(f,0) and p['initialized']:
    n=canonical(h.species); p['lifetime'][n]=p['lifetime'].get(n,0)+1
    p['lifetime_seen'][f]=observed[f]; changed=True
  observed.clear()
  for h in rows:
   fp=fingerprint(h); observed[fp]+=1
   if observed[fp]<=p['seen'].get(fp,0): continue
   changed=True
   if not p['initialized']: continue
   if not h.species:
    unknown+=1; k=str(h.species_hash); p['unresolved'][k]=p['unresolved'].get(k,0)+1; continue
   if h.fur and h.fur.startswith('Fabled '):
    n=canonical(h.species); p['great_ones'][n]=p['great_ones'].get(n,0)+1
   name={'Gray Wolf':'Grey Wolf','Ring-necked Pheasant':'Pheasant','Himalayan Tahr':'Tahr'}.get(h.species,h.species)
   if name in self.active:
    p['counts'][name]=p['counts'].get(name,0)+1; p['grind'][name]=p['grind'].get(name,0)+1; self.session[name]+=1
  for k,v in observed.items(): p['seen'][k]=max(v,p['seen'].get(k,0))
  if not p['initialized']: p['initialized']=True; changed=True
  if changed: self.persist()
  self.last_stamp=stamp
  unresolved=sum(not h.species for h in rows)
  self.message=f'Save connected • {len(rows)} recent entries • {unresolved} unresolved • historical totals incomplete'
  return True
 def toggle(self,name):
  if not self.poll(): return False
  if name in self.active: self.active.remove(name)
  else: self.active.add(name)
  self.data[self.profile]['active']=sorted(self.active); self.persist(); return True
 def count(self,name): return self.data.get(self.profile,{}).get('lifetime',{}).get(canonical(name),0)
 def count_label(self,name):
  return f'{self.count(name):,}+' if self.profile else '—'
 def great_ones(self,name):
  return self.data.get(self.profile,{}).get('great_ones',{}).get(canonical(name),0)
 def grind(self,name): return self.data.get(self.profile,{}).get('grind',{}).get(name,0)
 def reset_grind(self,name):
  if not self.poll(): return False
  self.data[self.profile]['grind'][name]=0; self.persist(); return True
 def import_lifetime(self):
  if not self.poll(): return False
  folder,_,_=detect()
  if not folder or str(folder.resolve())!=self.profile: return False
  rows=read_harvests(folder); p=self.data[self.profile]; observed=Counter(); historical=Counter()
  for h in rows:
   if not h.species: continue
   f=fingerprint(h); observed[f]+=1
   if observed[f]<=p['lifetime_seen'].get(f,0): continue
   historical[canonical(h.species)]+=1
  # On migration, overlap with old active-only counts is unknowable. Use the
  # larger of old tracked counts and retained historical counts, not their sum.
  if not p['historical_imported']:
   for n,v in historical.items():
    # old counts are captured at migration, not current counts
    legacy=p.get('legacy_counts',{}).get(n,0)
    p['lifetime'][n]=p['lifetime'].get(n,0)+max(0,v-legacy)
  else:
   for n,v in historical.items(): p['lifetime'][n]=p['lifetime'].get(n,0)+v
  for f,v in observed.items(): p['lifetime_seen'][f]=max(v,p['lifetime_seen'].get(f,0))
  p['historical_imported']=True; self.persist(); return True

