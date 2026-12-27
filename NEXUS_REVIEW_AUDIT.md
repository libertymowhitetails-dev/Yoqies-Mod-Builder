# Nexus Mods quarantine — source/build audit

**Status: incomplete — keep repository private until distribution rights and build inputs are reviewed.**

## Verified so far

- The uploaded source-review ZIP contains 62 entries. 60 also appear in the original `v1.0.0-rc1` source ZIP, and all 60 match that historical source byte-for-byte. The remaining two files are documentation prepared for GitHub.
- This comparison does **not** establish that the source matches the final Windows v1.0.0 EXE: PyInstaller binaries were not independently extracted and compared.
- The original Windows build kit contains `Mod Builder.spec`, now checked in here. It builds a one-folder program at `dist/Mod Builder/Mod Builder.exe` when all prerequisites exist.
- The uploaded Nexus archive includes nested runtime/resource ZIPs, PyInstaller EXE and DLLs. These are plausible reasons for automated quarantine, but Nexus has not identified which trigger applied.

## Missing build inputs and provenance to resolve

The historical PyInstaller spec expects the following directories, among other data:

- `reserve_icons/`, `scanner_reserve_icons/`, `wildlife_icons/`, `tab_icons/`
- `waypoint_data/`, `harvest_reader/data/`, `extended_species/`
- `app.ico` and other data files in the build root.

The actual bundled executable includes, under its `_internal` directory:

- `ammo_assets.zip`, `ammo_entities.zip`, `base_library.zip`
- `deployable_assets.zip`, `gameplay_assets.zip`, `lodge_assets.zip`, `player_assets.zip`
- `equipment_data.bin`, `catalog.json`, `ammo_names.json`, `header.png`
- Other runtime dependencies and resource files.

These are *inventory observations*, **not** evidence that the files may be redistributed. Each item needs provenance and license/permission review. Some game-derived materials may need to be generated locally from a legally obtained game rather than distributed.

## Required before Nexus review request

1. Establish a reliable and legal acquisition/build procedure for omitted dependencies and assets; verify third-party licenses.
2. Verify the complete source corresponds to the distributed v1.0.0 binary (or rebuild a release and upload that matching binary).
3. Test the build and standalone run on a clean Windows system.
4. Make a reviewable repository available to Nexus moderators through an appropriate access method (public only after rights review, or access explicitly arranged with Nexus).
5. Email `support@nexusmods.com` with the Nexus mod page, file ID, exact source link, and complete reproducible build steps. Do not claim the build is reproducible until it is.

**Nexus file under review:** https://www.nexusmods.com/thehuntercallofthewild/mods/1389 (file ID 3774).
