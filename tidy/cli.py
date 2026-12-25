import argparse
import shutil
from pathlib import Path

from . import journal
from .dupes import find_duplicates
from .planner import build_plan
from .scan import scan


def print_plan(folder, moves):
    if not moves:
        print("Nothing to do, the folder is already clean.")
        return
    for m in moves:
        print(f"  {m.src.name}  ->  {m.dst.relative_to(folder)}")
    print(f"\n{len(moves)} file(s) to move")


def confirm(question):
    try:
        answer = input(f"{question} [y/N] ")
    except EOFError:
        return False
    return answer.strip().lower() in ("y", "yes")


def cmd_sort(args):
    folder = Path(args.path).expanduser().resolve()
    files = scan(folder)
    extra = []
    if args.dupes:
        for group in find_duplicates(files):
            extra += [info.path for info in group[1:]]
    moves = build_plan(folder, files, args.by, extra)
    print_plan(folder, moves)
    if not moves or args.dry_run:
        return 0
    if not args.yes and not confirm("Move these files?"):
        print("Cancelled.")
        return 1
    done = []
    for m in moves:
        m.dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(m.src), str(m.dst))
        done.append((m.src, m.dst))
    journal.save(folder, done)
    print("Done. Changed your mind? Run: python -m tidy undo " + str(folder))
    return 0


def remove_empty_dirs(folder, dirs):
    # deepest first, so Images/2024-05 goes before Images
    for d in sorted(set(dirs), key=lambda p: len(p.parts), reverse=True):
        while d != folder and d.is_dir() and not any(d.iterdir()):
            d.rmdir()
            d = d.parent


def cmd_undo(args):
    folder = Path(args.path).expanduser().resolve()
    data = journal.load(folder)
    if not data or not data["moves"]:
        print("Nothing to undo.")
        return 0
    print(f"Last operation: {data['time']}, {len(data['moves'])} file(s)")
    if not args.yes and not confirm("Put them back?"):
        print("Cancelled.")
        return 1
    for src, dst in reversed(data["moves"]):
        shutil.move(str(dst), str(src))
    remove_empty_dirs(folder, [dst.parent for _, dst in data["moves"]])
    journal.clear(folder)
    print("Undone.")
    return 0


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


def cmd_dupes(args):
    folder = Path(args.path).expanduser().resolve()
    groups = find_duplicates(scan(folder))
    if not groups:
        print("No duplicates found.")
        return 0
    wasted = 0
    for group in groups:
        keep, *extra = group
        print(f"{keep.path.name}  ({human_size(keep.size)})")
        for info in extra:
            print(f"  same: {info.path.name}")
            wasted += info.size
    print(f"\n{len(groups)} group(s), {human_size(wasted)} can be freed")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tidy", description="Sort a downloads folder.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("sort", help="move files into folders by type and date")
    p.add_argument("path")
    p.add_argument("--by", choices=["type", "date", "both"], default="both")
    p.add_argument("--dry-run", action="store_true", help="only show the plan")
    p.add_argument("--dupes", action="store_true",
                   help="move extra copies of the same file to _duplicates/")
    p.add_argument("-y", "--yes", action="store_true", help="do not ask, just move")
    p.set_defaults(func=cmd_sort)

    p = sub.add_parser("dupes", help="show duplicate files")
    p.add_argument("path")
    p.set_defaults(func=cmd_dupes)

    p = sub.add_parser("undo", help="put files back after the last sort")
    p.add_argument("path")
    p.add_argument("-y", "--yes", action="store_true")
    p.set_defaults(func=cmd_undo)

    args = parser.parse_args(argv)
    return args.func(args)
