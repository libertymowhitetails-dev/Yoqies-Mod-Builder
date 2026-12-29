# Flat-asset Windows build — experimental branch

**This is a source change, not a downloadable executable. It has NOT passed a Windows rebuild or a security review.**

The original compiled v1.0.0 download contains seven resource ZIPs inside the outer ZIP. Nexus documents that nested archives may be rejected because they cannot be scanned.

This branch changes resource loading to accept unpacked folders (the old ZIPs still work locally). It also adds a helper that turns the seven ZIP files into directories **on the owner's own PC**, and a revised PyInstaller spec that bundles the directories instead of the ZIPs.

## Build steps (Windows, only with legally obtained resource files)

1. Check out branch `nexus-flat-assets`.
2. Obtain **authorized** copies of the seven required resource archives at the project root. The source repository intentionally excludes them.
3. Make sure the required application icon, UI artwork and other runtime data are present with appropriate permission. Also obtain the `deca/` code from its licensed source and include applicable notices. The current source repository omits these.
4. Run `python tools/unpack_assets.py`. It validates the ZIPs, unpacks them to seven folders and writes `FLAT_ASSET_MANIFEST.json`. It does not delete or replace your archives.
5. Run `BUILD_WINDOWS.bat` on Windows with 64-bit Python 3.13 and internet access. It should produce `dist\\Mod Builder\\Mod Builder.exe` with the folder resources under `_internal`.
6. Inspect the output ZIP and confirm no `.zip` files remain within it; run full functional tests (scanner, gameplay, installer, all six scopes, rollback, tracker, and optional pack behavior) on a clean Windows system with the game closed during edits.
7. Scan the resulting EXE independently, review any detections, and investigate/provide a reproducible source and resource-provenance trail before public distribution. Do not encourage users to disable antivirus.
8. Verify resource redistribution rights. The code's MIT licenses do **not** cover game-derived art/binary files, and optional third-party packs also need separate permission.

**Note:** The `extended_species/` folder is intentionally excluded from the compiled package. Users may provide their own legally obtained compatible packs separately. The old release remains unchanged.

This branch addresses only a *packaging* obstacle. It cannot clear Nexus quarantine or prove the executable is safe.
