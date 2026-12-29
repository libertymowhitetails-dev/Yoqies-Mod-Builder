"""Static verification of a Windows PyInstaller onedir output.

This is a file-integrity and layout check ONLY; it is not an antivirus scan,
behavioral test, permission review, or validation that the EXE will start.
"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist" / "Mod Builder"
REQUIRED = ("ammo_assets", "ammo_entities", "base_library",
            "deployable_assets", "gameplay_assets", "lodge_assets",
            "player_assets")

def main():
    errors = []
    exe = DIST / "Mod Builder.exe"
    internal = DIST / "_internal"
    if not exe.is_file():
        errors.append("Missing compiled executable: " + str(exe))
    for name in REQUIRED:
        folder = internal / name
        if not folder.is_dir() or not any(p.is_file() for p in folder.rglob("*")):
            errors.append("Missing/empty extracted resource folder: " + str(folder))
    embedded = sorted(p for p in DIST.rglob("*.zip") if p.is_file())
    if embedded:
        errors.extend("Nested ZIP in build: " + str(p) for p in embedded)
    for path in DIST.rglob("*") if DIST.exists() else ():
        if path.is_symlink():
            errors.append("Unexpected symbolic link in Windows distribution: " + str(path))
    if errors:
        for item in errors:
            print("FAIL:", item)
        sys.exit(1)
    manifest = {}
    for path in sorted(DIST.rglob("*")):
        if path.is_file():
            manifest[path.relative_to(DIST).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    report = ROOT / "WINDOWS_DIST_SHA256.json"
    report.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("PASS: EXE present, required extracted directories present, no nested ZIPs.")
    print("Static file hashes written to", report)
    print("NOTE: Clean Windows run tests, malware assessment and distribution permissions remain required.")

if __name__ == "__main__":
    main()
