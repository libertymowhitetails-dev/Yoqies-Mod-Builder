"""Install original reserve packs together, refusing incompatible overrides."""
import json, zipfile
from pathlib import Path
from detection import game_candidates
ROOT=Path(__file__).parent/'extended_species'
PACKS=json.loads((ROOT/'manifest.json').read_text())
ALLOWED={r for v in PACKS.values() for r in v['paths']}
def payload(ids):
    ids=set(map(str,ids)); result={}
    if not ids:return result
    for key in ['core',*sorted(ids)]:
        with zipfile.ZipFile(ROOT/PACKS[key]['source']) as z:
            for r in PACKS[key]['paths']:
                b=z.read('dropzone/'+r)
                if r in result and result[r]!=b:raise RuntimeError('Conflicting species pack asset: '+r)
                result[r]=b
    return result
def active():
    from installer import digest,CONFIG
    games=list(dict.fromkeys(p.resolve() for p in game_candidates()))
    if len(games)!=1:return set()
    state=CONFIG.parent/'InstalledMods'/(digest(str(games[0]).encode())+'.json')
    old=json.loads(state.read_text()) if state.exists() else {}
    return {k for k in PACKS if k!='core' and f'settings/hp_settings/reserve_{k}.bin' in old.get('extended',{})}
def change(key,enable):
    from installer import install
    ids=active(); ids.add(str(key)) if enable else ids.discard(str(key))
    games=list(dict.fromkeys(p.resolve() for p in game_candidates()))
    if ids and len(games)==1 and (games[0]/'dropzone/global/global_animal_types.blo').exists():raise RuntimeError('Remove existing rarity/fur overrides before enabling Extended Species.')
    return install(payload(ids),'extended')
