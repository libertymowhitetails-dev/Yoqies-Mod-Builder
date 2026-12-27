# Yoqie's Mod Builder

Standalone Windows modding toolkit for **theHunter: Call of the Wild** (Steam). Unofficial, fan-made software.

**Status:** v1.0.0 source publication in progress. This repository is private while source, build dependencies and asset-redistribution rights are reviewed. The Windows executable is distributed separately through the Nexus Mods listing and is presently under automated quarantine review.

## Development setup

- Windows with Python 3.13 (the project was developed using Python 3.13; other versions are not yet verified).
- Install dependencies: `python -m pip install -r requirements.txt`
- Run source entry point: `python main.py`

**Important:** The source code depends on additional artwork, game-derived binary data and resource bundles which have not been included pending redistribution-rights review. The checked-in source alone is **not yet sufficient to reproduce the full packaged EXE**. See `BUILD.md` when available for the build procedure and missing inputs. Do not copy unlicensed game assets into this repository.

## Safety and usage

Use in single-player only. Back up saved games and close the game before changing mods or resetting animal populations. Read-only population scanning uses save files rather than live game memory.

## Credits

- Yoqie — project design, integration and testing.
- [RyMaxim's cotw-mod-builder](https://github.com/RyMaxim/cotw-mod-builder) — reference implementation; review `REFERENCE_LICENSE.txt` for the relevant MIT notice.
- [Waypoint](https://github.com/hakkitoudouble/waypoint) — referenced save-file analysis components; retained upstream notices and license must accompany any incorporated files.
- DECA contributors — game-file inspection tooling.

Game assets and marks remain the property of their respective owners. Code licenses do not grant permission to redistribute game assets. A license for the original project code has **not yet been selected**; do not assume the repository is broadly licensed for reuse.
