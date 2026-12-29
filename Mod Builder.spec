from pathlib import Path
root = Path(SPECPATH)
required = ['ammo_assets', 'ammo_entities', 'base_library', 'deployable_assets',
            'gameplay_assets', 'lodge_assets', 'player_assets']
missing = [name for name in required if not (root / name).is_dir()]
if missing:
    raise RuntimeError("Run python tools/unpack_assets.py first; missing folders: " + ", ".join(missing))
datas = [(str(p), '.') for p in root.iterdir()
         if p.is_file() and p.suffix.lower() in ('.json', '.bin', '.bl', '.blo', '.png', '.txt')]
for name in required + ['reserve_icons', 'scanner_reserve_icons', 'wildlife_icons',
                        'tab_icons', 'waypoint_data', 'harvest_reader/data']:
    p = root / name
    if p.exists():
        datas.append((str(p), name))
if (root / 'harvest_reader/LICENSE').is_file():
    datas.append((str(root / 'harvest_reader/LICENSE'), 'harvest_reader'))
a = Analysis(['main.py'], pathex=[str(root)], binaries=[], datas=datas,
             hiddenimports=['numba','openpyxl'], hookspath=[],
             runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='Mod Builder',
          debug=False, strip=False, upx=False, console=False, icon=str(root/'app.ico'))
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='Mod Builder')
