from asset_store import AssetArchive
import os
os.environ.setdefault("NUMBA_DISABLE_JIT","1")
"""Adapted from RyMaxim COTW Mod Builder 2.10.0 (MIT). Build in temporary staging only."""
from pathlib import Path
import tempfile,zipfile,json,struct,shutil,io
ROOT=Path(__file__).parent
ASSETS=ROOT/'gameplay_assets.zip'
ANIMAL='global/global_animal_types.blo'
ARCHIVE='global/global_animal_types.bl'
REWARD='settings/hp_settings/player_rewards.bin'
LURE='settings/hp_settings/animal_interest.bin'
def assets():
 with AssetArchive(ASSETS) as z:return {n:z.read(n) for n in z.namelist()}
def allowed_paths():
 with AssetArchive(ASSETS) as z:
  return {ANIMAL,ARCHIVE,REWARD,LURE}|{n.replace('modded/no_intro/','') for n in z.namelist() if n.startswith('modded/no_intro/')}|{n.replace('modded/scope_lenses/','models/hp_sights/lenses/textures/') for n in z.namelist() if n.startswith('modded/scope_lenses/')}
def population_patch(data, reserve_id, multiplier):
 from modbuilder.plugins.increase_reserve_population import _population_updates,TROPHY_LODGE_IDS
 from deca.ff_rtpc import rtpc_from_binary
 import io
 if reserve_id in TROPHY_LODGE_IDS or multiplier==1:return data
 if not .1<=multiplier<=8:raise ValueError('Population multiplier out of range')
 out=bytearray(data)
 for u in _population_updates(rtpc_from_binary(io.BytesIO(data)).root_node,multiplier,reserve_id):struct.pack_into('<I',out,u['offset'],u['value'])
 return bytes(out)
def payload(render=0,rare=0,diamond=0,xp=1,cash=1,lures=None,intro=False,scopes=False):
 from modbuilder import mods,mods2
 from modbuilder.plugins import increase_render_distance as rd,increase_rare_furs as rf,increase_diamond_spawns as ds,increase_xp_reward as xr,increase_cash_reward as cr
 from fur_archive import member
 a=assets(); result={}
 with tempfile.TemporaryDirectory() as tmp:
  mods.APP_DIR_PATH=Path(tmp); mods.ORG_DIR_PATH=Path(tmp)/'org'; mods.MOD_PATH=Path(tmp)/'mod/dropzone'
  def stage(n):
   p=mods.MOD_PATH/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(a[n]);return p
  if render or rare or diamond:
   p=stage(ANIMAL)
   if render:
    if render not in (500,750,1000):raise ValueError('Invalid render preset')
    rd.process(dict.fromkeys(['spawn_distance','despawn_distance','bird_spawn_distance','bird_despawn_distance'],float(render)))
   if rare:rf.process({'rare_fur_increase':rare,'include_quest_only_furs':False})
   if diamond:ds.process({'weight_bias':diamond})
   b=p.read_bytes(); original=a[ANIMAL]; archive=a[ARCHIVE]
   from deca.ff_aaf import extract_aaf,compress_aaf
   from deca.file import ArchiveFile
   archive=extract_aaf(ArchiveFile(io.BytesIO(archive))); off,size=member(archive)
   if size!=len(b) or archive[off:off+size]!=original:raise ValueError('Reference archive mismatch')
   raw=archive[:off]+b+archive[off+size:]; packed=io.BytesIO();compress_aaf(io.BytesIO(raw),packed)
   assert extract_aaf(ArchiveFile(io.BytesIO(packed.getvalue())))==raw
   result.update({ANIMAL:b,ARCHIVE:packed.getvalue()})
  if xp!=1 or cash!=1:
   p=stage(REWARD); updates=[]
   if xp!=1:updates+=xr.update_values_at_coordinates({'xp_reward_multiplier':float(xp),'weapon_score_multiplier':1.0})
   if cash!=1:updates+=cr.update_values_at_coordinates({'cash_reward_multiplier':float(cash)})
   mods2.apply_coordinate_updates_to_file(REWARD,updates);mods2.deserialize_adf(REWARD);result[REWARD]=p.read_bytes()
  if lures:
   p=stage(LURE); names=json.loads(a['lookups/settings/hp_settings/animal_interest.json'])['equipment_name_hash']; out=bytearray(p.read_bytes()); count=0
   prefixes={'equipment_prc_caller':'remote','equipment_lure_caller':'handheld','equipment_lure_scent':'scent','equipment_lure_decoy':'decoy','equipment_bait_site':'feeder'}
   for node in mods.open_rtpc(p).child_table:
    name=names[str(node.name_hash)] or ''
    key=next((v for k,v in prefixes.items() if name.startswith(k)),None)
    if key in lures:
     prop=node.prop_map[2080442156];struct.pack_into('<f',out,prop.data_pos,float(lures[key]));count+=1
   if not count:raise ValueError('No lure ranges found')
   result[LURE]=bytes(out)
  for n,b in a.items():
   if intro and n.startswith('modded/no_intro/'):result[n.replace('modded/no_intro/','')]=b
   if scopes and n.startswith('modded/scope_lenses/'):result[n.replace('modded/scope_lenses/','models/hp_sights/lenses/textures/')]=b
 return result
