"""Read-only discovery; settings are stored outside game and save folders."""
import os, re, json
from pathlib import Path
CONFIG=Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'.config')))/'YoqiesModBuilder'/'settings.json'
def settings():
    try:
        obj=json.loads(CONFIG.read_text(encoding='utf-8')); return obj if isinstance(obj,dict) else {}
    except (OSError,ValueError): return {}
def remember(key,value):
    obj=settings(); obj[key]=str(value); CONFIG.parent.mkdir(parents=True,exist_ok=True)
    tmp=CONFIG.with_suffix('.tmp'); tmp.write_text(json.dumps(obj,indent=2),encoding='utf-8'); tmp.replace(CONFIG)
def population_files(folder):
    try: return sorted((p for p in Path(folder).iterdir() if p.is_file() and re.fullmatch(r'animal_population_\d+',p.name)), key=lambda p:int(p.name.rsplit('_',1)[1]))
    except OSError: return []
def save_candidates():
    docs=[Path.home()/'Documents']
    for key in ('OneDrive','OneDriveConsumer','OneDriveCommercial'):
        if os.environ.get(key): docs.append(Path(os.environ[key])/'Documents')
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders') as k:
            docs.insert(0,Path(os.path.expandvars(winreg.QueryValueEx(k,'Personal')[0])))
    except (ImportError,OSError): pass
    found=[]
    for d in docs:
        root=d/'Avalanche Studios'/'COTW'/'Saves'
        try: candidates=[root,*root.iterdir()]
        except OSError: continue
        for p in candidates:
            if population_files(p) and p not in found: found.append(p)
    return found
def valid_game(p): return (Path(p)/'theHunterCotW_F.exe').is_file()
def game_candidates():
    roots=[Path(os.environ.get('ProgramFiles(x86)',r'C:\Program Files (x86)'))/'Steam',Path(os.environ.get('ProgramFiles',r'C:\Program Files'))/'Steam']
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as k: roots.insert(0,Path(winreg.QueryValueEx(k,'SteamPath')[0]))
    except (ImportError,OSError): pass
    libraries=list(roots)
    for root in roots:
        try: s=(root/'steamapps'/'libraryfolders.vdf').read_text(encoding='utf-8')
        except OSError: continue
        libraries.extend(Path(x.replace('\\\\','\\')) for x in re.findall(r'"path"\s*"([^"]+)"',s))
    return list(dict.fromkeys(p for r in libraries if valid_game(p:=r/'steamapps'/'common'/'theHunterCotW')))
def detect():
    s=settings(); saves=save_candidates(); games=game_candidates()
    saved=s.get('save'); game=s.get('game')
    return (Path(saved) if saved and population_files(saved) else saves[0] if len(saves)==1 else None, Path(game) if game and valid_game(game) else games[0] if len(games)==1 else None, saves)
