"""Read bundled game resource entries from an extracted directory or legacy ZIP.

The extracted-directory mode allows release packages without ZIP-in-ZIP bundles.
No game resources are bundled with this source file.
"""
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


class AssetArchive:
    def __init__(self, archive_path):
        self.archive_path = Path(archive_path)
        self.directory = self.archive_path.with_suffix("")
        self._zip = None
        if not self.directory.is_dir():
            self._zip = ZipFile(self.archive_path, "r")

    def __enter__(self):
        return self

    def __exit__(self, exception_type, exception, traceback):
        if self._zip is not None:
            self._zip.close()

    def namelist(self):
        if self._zip is not None:
            return self._zip.namelist()
        return sorted(
            file.relative_to(self.directory).as_posix()
            for file in self.directory.rglob("*") if file.is_file()
        )

    def read(self, name):
        if self._zip is not None:
            return self._zip.read(name)
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("Invalid archive member path: " + str(name))
        target = self.directory.joinpath(*path.parts)
        if not target.is_file():
            raise KeyError(name)
        return target.read_bytes()
