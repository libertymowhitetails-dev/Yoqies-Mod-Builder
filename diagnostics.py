from asset_store import AssetArchive
from pathlib import Path
import re, zipfile, json, subprocess
from detection import game_candidates, CONFIG
from installer import digest, target

def report():
    games=list(dict.fromkeys(p.resolve() for p in game_candidates()))
    if len(games)!=1:return 'Expected one Steam game installation; found '+str(len(games))
    root=games[0]; lines=[f'Game: {root}',f'Dropzone: {root / "dropzone"}',f'Archives directory exists: {(root / "archives_win64").is_dir()}']
    steam=root.parents[2]
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as k: steam=Path(winreg.QueryValueEx(k,'SteamPath')[0])
    except (ImportError,OSError): pass
    try:
        cmd=subprocess.run(['powershell','-NoProfile','-Command',"Get-CimInstance Win32_Process -Filter \"Name='theHunterCotW_F.exe'\" | Select-Object -ExpandProperty CommandLine"],capture_output=True,text=True,timeout=10,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)).stdout.strip()
        if cmd: lines.append('Running game command: '+cmd)
    except (OSError,subprocess.SubprocessError): pass
    found=False
    for p in steam.glob('userdata/*/config/localconfig.vdf'):
        try:
            s=p.read_text(encoding='utf-8',errors='replace')
            for m in re.finditer(r'"518790"\s*\{((?:[^{}]|\{[^{}]*\})*)\}',s,re.S):
                found=True; opt=re.search(r'"LaunchOptions"\s*"([^"\n]*)"',m[1]); val=opt[1] if opt else ''
                lines.append(f'Steam profile {p.parents[1].name}: {val or "No launch options found by parser"}')
                lines.append('Dropzone arguments: '+('present' if '--vfs-fs dropzone' in val and '--vfs-archive archives_win64' in val else 'missing or incomplete'))
        except OSError: continue
    if not found:lines.append('Steam launch options could not be verified; check Steam Properties manually.')
    state=CONFIG.parent/'InstalledMods'/(digest(str(root).encode())+'.json')
    old=json.loads(state.read_text()) if state.exists() else {}
    with AssetArchive(Path(__file__).parent/'ammo_assets.zip') as z:
        for scope, entries in old.items():
            lines.append(f'{scope}: {len(entries)} managed overrides')
            for rel,h in entries.items():
                p=target(root,rel); b=p.read_bytes() if p.is_file() else None
                status='NOT INSTALLED (previous record)' if b is None else ('OK' if digest(b)==h else 'CHANGED')
                if scope=='ammo' and b is not None and rel in z.namelist():status+='; '+('differs from original' if b!=z.read(rel) else 'IDENTICAL TO ORIGINAL')
                lines.append(f'{status}: {rel}')
    if target(root,'global/global_animal_types.bl').is_file() and target(root,'global/global_animal_types.blo').is_file():
        try:
            from fur_archive import MEMBER, ARCHIVE, member
            a=target(root,ARCHIVE).read_bytes(); b=target(root,MEMBER).read_bytes()
            if a.startswith(b"AAF"):
                import io
                from deca.ff_aaf import extract_aaf
                from deca.file import ArchiveFile
                a=extract_aaf(ArchiveFile(io.BytesIO(a)))
            off,size=member(a)
            lines.append('Fur embedded/standalone match: '+('OK' if a[off:off+size]==b else 'MISMATCH'))
        except Exception as e:lines.append('Fur archive verification failed: '+str(e))
    if not old:lines.append('No managed installation recorded.')
    lines.append('Disk verification does not prove the game loaded overrides.')
    return '\n'.join(lines)
