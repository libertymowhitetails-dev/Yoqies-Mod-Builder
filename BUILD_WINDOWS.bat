@echo off
setlocal
cd /d "%~dp0"
if not exist "Mod Builder.spec" (
  echo The original PyInstaller spec and licensed runtime resources are required.
  echo See BUILD.md. This source-only repository is not yet fully buildable.
  exit /b 1
)
python -m venv .build-venv || goto fail
call .build-venv\Scripts\activate.bat || goto fail
python -m pip install -r requirements.txt pyinstaller || goto fail
python -m PyInstaller --clean --noconfirm "Mod Builder.spec" || goto fail
python tools\verify_windows_dist.py || goto fail
if not exist "dist\Mod Builder\Mod Builder.exe" goto fail
echo Build complete: dist\Mod Builder\Mod Builder.exe
exit /b 0
:fail
echo Build failed; review the error above and BUILD.md.
exit /b 1
