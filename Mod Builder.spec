from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files
root = Path(SPECPATH)
datas = [(str(p), '.') for p in root.iterdir() if p.is_file() and p.suffix in ('.zip','.json','.bin','.bl','.blo','.png','.txt')]
for name in ('reserve_icons','scanner_reserve_icons','wildlife_icons','tab_icons','waypoint_data','harvest_reader/data','extended_species'):
    datas.append((str(root/name), name))
datas += [(str(root/'harvest_reader/LICENSE'), 'harvest_reader')]
a = Analysis(['main.py'], pathex=[str(root)], binaries=[], datas=datas, hiddenimports=['numba','openpyxl'], hookspath=[], runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz,a.scripts,[],exclude_binaries=True,name='Mod Builder',debug=False,strip=False,upx=False,console=False,icon=str(root/'app.ico'))
coll = COLLECT(exe,a.binaries,a.datas,strip=False,upx=False,name='Mod Builder')
