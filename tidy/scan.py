from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# browsers keep these while the download is not finished
PARTIAL = (".crdownload", ".part", ".download", ".tmp")


@dataclass
class FileInfo:
    path: Path
    size: int
    mtime: float

    @property
    def month(self):
        return datetime.fromtimestamp(self.mtime).strftime("%Y-%m")


def scan(folder):
    """Files right in the folder, without going into subfolders."""
    folder = Path(folder)
    files = []
    for p in sorted(folder.iterdir()):
        if p.name.startswith("."):
            continue
        if p.is_symlink() or not p.is_file():
            continue
        if p.name.lower().endswith(PARTIAL):
            continue
        st = p.stat()
        files.append(FileInfo(p, st.st_size, st.st_mtime))
    return files
