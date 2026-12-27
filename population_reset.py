"""Offline population-only quarantine; never touch need zones or other progress."""
import re, subprocess, os, shutil, json, hashlib, uuid
from pathlib import Path
from detection import CONFIG

def game_closed():
    if os.name != 'nt': return False
    result=subprocess.run(['tasklist','/FO','CSV','/NH'],capture_output=True,text=True,check=True,creationflags=0x08000000)
    return bool(result.stdout.strip()) and 'thehuntercotw' not in result.stdout.lower()

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def targets(folder,key):
    if not re.fullmatch(r'animal_population_\d+',key): raise ValueError('Invalid population name')
    folder=Path(folder).resolve()
    if not (folder/key).is_file(): raise ValueError('Active population missing')
    return [p for p in [folder/key,*[folder/'slots'/str(i)/key for i in range(3)],*[folder/'slots'/('slot_'+str(i))/key for i in range(3)],*[folder/('slot_'+str(i))/key for i in range(3)]] if p.is_file() and p.resolve().is_relative_to(folder) and not p.is_symlink()]

def wipe(folder,key):
    if not game_closed(): raise RuntimeError('Close the game first; process check must succeed.')
    folder=Path(folder).resolve(); files=targets(folder,key); backup=CONFIG.parent/'PopulationBackups'/uuid.uuid4().hex; backup.mkdir(parents=True)
    entries=[]
    for p in files:
        rel=p.relative_to(folder); dst=backup/'files'/rel; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,dst)
        if digest(p)!=digest(dst): raise RuntimeError('Backup verification failed')
        entries.append({'path':str(rel),'sha256':digest(dst)})
    (backup/'manifest.json').write_text(json.dumps({'folder':str(folder),'key':key,'files':entries},indent=2))
    if not game_closed() or any(digest(folder/e['path'])!=e['sha256'] for e in entries): raise RuntimeError('Game or files changed; wipe cancelled')
    removed=[]
    try:
        for p in files:
            if not game_closed(): raise RuntimeError('Game started during wipe')
            p.unlink(); removed.append(p)
    except Exception:
        for p in removed: shutil.copy2(backup/'files'/p.relative_to(folder),p)
        raise
    return backup

def restore(folder,manifest):
    if not game_closed(): raise RuntimeError('Close the game first.')
    folder=Path(folder).resolve(); manifest=Path(manifest); data=json.loads(manifest.read_text()); key=data['key']
    if Path(data['folder']).resolve()!=folder or not re.fullmatch(r'animal_population_\d+',key): raise ValueError('Backup does not match selected save folder')
    pairs=[]
    for e in data['files']:
        rel=Path(e['path']); dst=folder/rel; src=manifest.parent/'files'/rel
        if rel.is_absolute() or '..' in rel.parts or rel.name!=key or not dst.resolve().is_relative_to(folder) or dst.is_symlink() or digest(src)!=e['sha256']: raise ValueError('Invalid backup entry')
        if dst.exists(): raise ValueError('Restore refuses to overwrite an existing population. Back it up and wipe it first.')
        pairs.append((src,dst))
    for src,dst in pairs: dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
