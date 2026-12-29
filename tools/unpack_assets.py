"""Extract only known resource bundles for a locally built flat-asset release.

Only run this with resource archives you have permission to use. The ZIP files
are NOT removed. The PyInstaller spec deliberately bundles the extracted folders.
"""
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import hashlib
import json
import stat

BASE = Path(__file__).resolve().parents[1]
NAMES = (
    "ammo_assets", "ammo_entities", "base_library", "deployable_assets",
    "gameplay_assets", "lodge_assets", "player_assets",
)

def unpack(base=BASE):
    manifest = {}
    for stem in NAMES:
        source = base / (stem + ".zip")
        if not source.is_file():
            raise FileNotFoundError("Missing required resource archive: " + str(source))
        destination = base / stem
        if destination.exists():
            raise FileExistsError("Remove existing asset directory before extraction: " + str(destination))
        record = {}
        with ZipFile(source) as archive:
            if archive.testzip() is not None:
                raise ValueError("Corrupt ZIP: " + str(source))
            for member in archive.infolist():
                part = PurePosixPath(member.filename)
                if not part.parts or part.is_absolute() or ".." in part.parts:
                    raise ValueError("Unsafe member path: " + member.filename)
                if stat.S_ISLNK((member.external_attr >> 16) & 0xFFFF):
                    raise ValueError("Symbolic links are not supported: " + member.filename)
                if member.is_dir():
                    continue
                target = destination.joinpath(*part.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                content = archive.read(member)
                target.write_bytes(content)
                record[member.filename] = hashlib.sha256(content).hexdigest()
        manifest[stem] = record
        print(f"{stem}: {len(record)} files")
    (base / "FLAT_ASSET_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Flat resource folders created; originals retained, no binary modified.")

if __name__ == "__main__":
    unpack()
