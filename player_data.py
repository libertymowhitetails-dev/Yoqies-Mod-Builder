from asset_store import AssetArchive
from pathlib import Path
import tempfile,zipfile
import player_reference as ref
ROOT=Path(__file__).parent
SKILLS='settings/hp_settings/player_skills.bin'
TREES='settings/hp_settings/player_skill_trees.bin'
def catalog():
 return {mode:[(group,name,ref.name_to_key(name),ref.get_skill_options(ref.name_to_key(name))) for group,names in groups.items() for name in names] for mode,groups in [('Perks',ref.PERKS),('Skills',ref.SKILLS)]}
def payload(edits):
 from modbuilder import mods,mods2
 result={}
 with tempfile.TemporaryDirectory() as tmp,AssetArchive(ROOT/'player_assets.zip') as z:
  old=(mods.APP_DIR_PATH,mods.ORG_DIR_PATH,mods.MOD_PATH)
  try:
   mods.APP_DIR_PATH=Path(tmp);mods.ORG_DIR_PATH=Path(tmp)/'org';mods.MOD_PATH=Path(tmp)/'mod'
   for file in (SKILLS,TREES):
    for base in (mods.ORG_DIR_PATH,mods.MOD_PATH):
     p=base/file;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(file))
   for key,values in edits.items():
    options=ref.get_skill_options(key)
    if key=='skill_tier_cost':
     if not values.get('reduce_skill_tier_cost'):continue
    elif not options:raise ValueError('Unknown ability: '+key)
    elif all(values.get(ref.name_to_key(o['name']))==o['default'] for o in options):continue
    file=TREES if key=='skill_tier_cost' else SKILLS
    updates=getattr(ref,'process_'+key)(values)
    for u in updates:u['allow_new_data']=True
    
    for u in updates:mods2.apply_coordinate_updates_to_file(file,[u])
    mods2.deserialize_adf(file)
   for file in (SKILLS,TREES):
    b=(mods.MOD_PATH/file).read_bytes()
    if b!=z.read(file):result[file]=b
  finally:mods.APP_DIR_PATH,mods.ORG_DIR_PATH,mods.MOD_PATH=old
 return result
