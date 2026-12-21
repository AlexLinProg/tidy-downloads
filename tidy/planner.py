from dataclasses import dataclass
from pathlib import Path

from .rules import category_for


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


def free_name(dst, taken):
    """report.pdf -> report (1).pdf if the name is already used"""
    if not dst.exists() and dst not in taken:
        return dst
    n = 1
    while True:
        cand = dst.with_name(f"{dst.stem} ({n}){dst.suffix}")
        if not cand.exists() and cand not in taken:
            return cand
        n += 1


def build_plan(folder, files, by="both"):
    moves = []
    taken = set()
    for info in files:
        dst = free_name(target_dir(folder, info, by) / info.path.name, taken)
        taken.add(dst)
        moves.append(Move(info.path, dst))
    return moves
