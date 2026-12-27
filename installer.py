"""Install only validated COTW overrides; preserve unrelated mods."""
from pathlib import Path
import os, re, json, hashlib, tempfile, uuid, shutil
from detection import game_candidates, CONFIG
from population_reset import game_closed

def digest(b): return hashlib.sha256(b).hexdigest()
def target(root, rel):
    from lodge_data import allowed_paths
    from gameplay_data import allowed_paths as gameplay_paths
    from extended_data import ALLOWED
    lodge_allowed = rel in allowed_paths() or rel in gameplay_paths() or rel in ALLOWED
    if not lodge_allowed and rel not in ('global/global_animal_types.blo','global/global_animal_types.bl','settings/hp_settings/equipment_data.bin','settings/hp_settings/player_skills.bin','settings/hp_settings/player_skill_trees.bin') and not re.fullmatch(r'settings/hp_settings/reserve_\d+\.bin',rel) and not re.fullmatch(r'editor/entities/hp_weapons/ammunition/(?:[a-zA-Z0-9_]+/)*[a-zA-Z0-9_]+\.(?:ammotunec|ee)',rel): raise ValueError('Unsupported mod path: '+rel)
    p=root/'dropzone'/rel
    for q in [p,*p.parents]:
        if q==root: break
        if q.is_symlink() or getattr(q,'is_junction',lambda:False)(): raise ValueError('Linked installation path refused')
    if not p.resolve().is_relative_to(root/'dropzone'): raise ValueError('Unsafe destination')
    return p

def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    fd,n=tempfile.mkstemp(dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(b)
        os.replace(n,p)
    finally:
        if os.path.exists(n): os.unlink(n)

def install(payload,scope):
    games=list(dict.fromkeys(p.resolve() for p in game_candidates()))
    if len(games)!=1: raise RuntimeError('Exactly one Steam COTW installation must be detected. No files changed.')
    root=games[0]
    if not game_closed(): raise RuntimeError('Close COTW before installing mods.')
    if scope not in ('ammo','fur','magazine','deployables','lodges','lodge_limit','lodge_mount','gameplay','player','extended'): raise ValueError('Unknown scope')
    state=CONFIG.parent/'InstalledMods'/ (digest(str(root).encode())+'.json')
    old=json.loads(state.read_text()) if state.exists() else {}
    # Migrate the previous combined lodge scope without touching installed files.
    if scope in ('lodge_limit','lodge_mount') and 'lodges' in old:
        from lodge_data import LIMIT, allowed_paths
        legacy=old.pop('lodges')
        for r,h in legacy.items():
            if r not in allowed_paths(): raise RuntimeError('Unknown legacy lodge override: '+r)
            dest=old.setdefault('lodge_limit' if r==LIMIT else 'lodge_mount',{})
            if r in dest and dest[r]!=h: raise RuntimeError('Conflicting lodge ownership: '+r)
            dest[r]=h
    if scope in ('gameplay','fur') and old.get('extended') and any(r.startswith('global/global_animal_types.') for r in payload):
        raise RuntimeError('Remove Extended Species before installing global animal modifications.')
    previous=old.get(scope,{})
    paths={r:target(root,r) for r in set(previous)|set(payload)}
    before={r:p.read_bytes() if p.exists() else None for r,p in paths.items()}
    for r,b in before.items():
        if b is not None and (r not in previous or digest(b)!=previous[r]): raise RuntimeError('Existing external or changed override refused: '+r)
    backup=CONFIG.parent/'ModBackups'/uuid.uuid4().hex
    for r,b in before.items():
        if b is not None: write(backup/r,b)
    if not game_closed(): raise RuntimeError('Game started; installation cancelled')
    changed=[]
    try:
        for r,p in paths.items():
            if not game_closed(): raise RuntimeError('Game started during installation')
            if (p.read_bytes() if p.exists() else None)!=before[r]: raise RuntimeError('Destination changed during installation')
            if r in payload: write(p,payload[r])
            elif p.exists(): p.unlink()
            changed.append(r)
        for r,b in payload.items():
            if paths[r].read_bytes()!=b: raise RuntimeError("Installed file verification failed: "+r)
        old[scope]={r:digest(b) for r,b in payload.items()}
        write(state,json.dumps(old,indent=2).encode())
    except Exception:
        for r in reversed(changed):
            if before[r] is None: paths[r].unlink(missing_ok=True)
            else: write(paths[r],before[r])
        raise
    return root/'dropzone'
