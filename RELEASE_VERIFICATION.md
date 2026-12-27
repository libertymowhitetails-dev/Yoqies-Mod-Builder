# v1.0.0 uploaded release verification

Date checked: 2026-12-26. Checks are static only, performed against the actual files provided by the maintainer.

## File identities

- Nexus upload archive: `Yoqies-Mod-BuilderV1.0.0.zip`
- Archive SHA-256: `047970354fbe7b45477eab74746c349be68d0e97f27d72dbcf7832fdc593c441`
- Contained executable: `Yoqies-Mod-BuilderV1.0.0/Mod Builder.exe`
- EXE SHA-256: `a5751e8b4c201eeeb86e00b0cd2bbf00d854a16b31643c4946462e428a1a6e5f`

## Source comparison

The source-review archive contains 62 files. Exactly 60 corresponding entries in the original historical `Yoqies-Mod-Builder-v1.0.0-rc1.zip` match byte-for-byte; 2 are new review notes (`SOURCE_REVIEW_NOTES.md` and `GITHUB_UPLOAD_NOTE.txt`). All included `.py` files parsed with Python's `ast.parse` successfully.

**Caveat:** The release archive contains compiled Python components, not equivalent readable source. These comparisons cannot prove equivalence of GitHub sources to that EXE or prove application correctness.

## Nested archives in distributed executable

| Archive in `_internal/` | Files inside | ZIP integrity |
|---|---:|---|
| `ammo_assets.zip` | 125 | Pass |
| `ammo_entities.zip` | 125 | Pass |
| `base_library.zip` | 154 | Pass |
| `deployable_assets.zip` | 23 | Pass |
| `gameplay_assets.zip` | 30 | Pass |
| `lodge_assets.zip` | 5 | Pass |
| `player_assets.zip` | 2 | Pass |

ZIP integrity means files can be decompressed and CRCs match. **It does not establish malware safety, licensing permission, or correct game behavior.**

## Known remaining blockers

- The original PyInstaller spec references excluded images, game resources and data packs.
- The `deca/` module and required binary resource data are excluded from the source-review copy; provenance/redistribution rights must be resolved or inputs rebuilt locally from authorized sources.
- No clean Windows rebuild from this exact GitHub tree has been independently performed.
- Full third-party redistribution notices and the provenance of each resource archive have not been verified.
- Source repository is private. Nexus reviewers will require access to evaluate the code; do not claim it is publicly readable.

The Nexus file should remain quarantined pending moderation and permission review. Do not label this source tree a reproducible v1.0.0 release yet.
