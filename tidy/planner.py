from dataclasses import dataclass
from pathlib import Path

from .rules import category_for

DUPES_DIR = "_duplicates"


@dataclass
class Move:
    src: Path
    dst: Path


def target_dir(folder, info, by):
    parts = []
    if by in ("type", "both"):
        parts.append(category_for(info.path.name))
    if by in ("date", "both"):
        parts.append(info.month)
    return Path(folder).joinpath(*parts)


def split_ext(name):
    for double in (".tar.gz", ".tar.bz2", ".tar.xz"):
        if name.lower().endswith(double):
            return name[: -len(double)], name[-len(double):]
    p = Path(name)
    return p.stem, p.suffix


def free_name(dst, taken):
    """report.pdf -> report (1).pdf if the name is already used"""
    if not dst.exists() and dst not in taken:
        return dst
    stem, ext = split_ext(dst.name)
    n = 1
    while True:
        cand = dst.with_name(f"{stem} ({n}){ext}")
        if not cand.exists() and cand not in taken:
            return cand
        n += 1


def build_plan(folder, files, by="both", extra_copies=()):
    """extra_copies - paths of duplicate files, they go to _duplicates/ instead"""
    extra = set(extra_copies)
    moves = []
    taken = set()
    for info in files:
        if info.path in extra:
            base = Path(folder) / DUPES_DIR
        else:
            base = target_dir(folder, info, by)
        dst = free_name(base / info.path.name, taken)
        taken.add(dst)
        moves.append(Move(info.path, dst))
    return moves
