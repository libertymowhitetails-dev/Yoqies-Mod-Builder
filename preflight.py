"""Offline regression checks; never writes to the real game or saves."""
import tempfile, pathlib, zipfile, compileall, hashlib
from unittest.mock import patch
import gameplay_data as g, deployable_data as d, player_data as p, magazine_data as m, lodge_data as l, installer as i, ammo_data as a, entity_ammo as e
R=pathlib.Path(__file__).parent
assert compileall.compile_dir(str(R),quiet=1)
for f in R.glob('*.zip'):
 with zipfile.ZipFile(f) as z: assert z.testzip() is None,f
print('PASS source compilation and asset ZIPs')
assert not g.payload()
mods=g.payload(500,10,.05,2,2,dict.fromkeys(['remote','handheld','scent','decoy','feeder'],500),True,True)
assert len(mods)>4
print('PASS combined gameplay',len(mods))
res={}
for path,b in d.originals().items():
 edits={k:100 for k,(v,o) in d.records(b).items() if v}
 # use combined deployable generator once below
 res.update(edits)
files=d.payload(res)
for path,b in d.originals().items():
 current=files.get(path,b); out=g.population_patch(current,int(path.split('_')[-1].split('.')[0]),2)
 assert d.records(out)==d.records(current)
 if out!=b:files[path]=out
print('PASS combined reserve modifications',len(files))
abilities={}
for rows in p.catalog().values():
 for _,name,key,opts in rows:
  vals={p.ref.name_to_key(o['name']): (not o['default'] if o.get('style')=='boolean' else o['min'] if o['min']!=o['default'] else o['max']) for o in opts}
  p.payload({key:vals});abilities[key]=vals
player=p.payload(abilities);print('PASS individual and combined abilities',len(abilities))
b=(R/'equipment_data.bin').read_bytes(); rows=m.catalog(b); mag={m.REL:m.patch(b,{next(iter(rows)):30})};print('PASS magazine binary')
with zipfile.ZipFile(R/'ammo_assets.zip') as z:
 originals={n:z.read(n) for n in z.namelist() if n.endswith('.ammotunec')}
name=next(iter(originals)); b=originals[name]; ammo=e.payload({name:a.patch_classes(b,[1,2,3,4,5,6,7,8,9])},originals);print('PASS ammo archive')
with tempfile.TemporaryDirectory() as tmp:
 root=pathlib.Path(tmp)/'game';root.mkdir(); cfg=pathlib.Path(tmp)/'config'/'settings.json'; external=root/'dropzone'/'external.txt';external.parent.mkdir();external.write_text('keep')
 groups={'gameplay':mods,'deployables':files,'player':player,'magazine':mag,'ammo':ammo,'lodge_limit':l.payload(True,False)}
 with patch.object(i,'game_candidates',return_value=[root]),patch.object(i,'game_closed',return_value=True),patch.object(i,'CONFIG',cfg):
  for scope,data in groups.items():i.install(data,scope)
  for scope,data in groups.items():
   for rel,b in data.items():assert (root/'dropzone'/rel).read_bytes()==b
  for scope in groups:i.install({},scope)
  assert list(p for p in (root/'dropzone').rglob('*') if p.is_file())==[external]
print('PASS combined install/uninstall, external file preserved')
