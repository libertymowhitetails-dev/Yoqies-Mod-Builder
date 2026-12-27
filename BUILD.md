# Development and build notes

## Source setup (Windows)

1. Install 64-bit Python (the original build used Python 3.13).
2. From this repository directory, create a virtual environment: `python -m venv .build-venv`
3. Activate it: `.build-venv\Scripts\activate.bat`
4. Install Python dependencies: `python -m pip install -r requirements.txt pyinstaller`
5. Run from source: `python main.py`

## Original Windows executable build

The original local build kit used `python -m PyInstaller --clean --noconfirm "Mod Builder.spec"` and generated `dist\Mod Builder\Mod Builder.exe`. Keep the complete `dist\Mod Builder` folder together. The original spec collected resource ZIPs, JSON data, image directories, an `app.ico` and other runtime assets.

**Current limitation:** This repository deliberately omits game-extracted files, game art, proprietary resource ZIPs and third-party pack archives. Some Python modules expect those resources at runtime. Therefore running `main.py` or building with the spec is **not yet a full reproducible release**. Do not invent or substitute data and do not distribute omitted assets without verified permission.

To make the release reproducible, the maintainer must document authorized sources for all required resources, verify compatibility and checksum the exact v1.0.0 inputs. We are also reviewing whether third-party Python modules are correctly attributed and whether dependency notices are complete.

## Safety

The builder is for single-player use. Back up game saves. Close the game before installing/uninstalling modifications or resetting populations. Building this application does not itself modify the game.

## Licensing

Third-party license files and notices must remain alongside any redistributed corresponding code. No license has yet been selected for the maintainer's original portions of the repository. Ownership of code and game assets must be resolved before public redistribution.
