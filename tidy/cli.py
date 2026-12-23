import argparse
import shutil
from pathlib import Path

from .planner import build_plan
from .scan import scan


def print_plan(folder, moves):
    if not moves:
        print("Nothing to do, the folder is already clean.")
        return
    for m in moves:
        print(f"  {m.src.name}  ->  {m.dst.relative_to(folder)}")
    print(f"\n{len(moves)} file(s) to move")


def cmd_sort(args):
    folder = Path(args.path).expanduser().resolve()
    moves = build_plan(folder, scan(folder), args.by)
    print_plan(folder, moves)
    if not moves or args.dry_run:
        return 0
    for m in moves:
        m.dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(m.src), str(m.dst))
    print("Done.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tidy", description="Sort a downloads folder.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("sort", help="move files into folders by type and date")
    p.add_argument("path")
    p.add_argument("--by", choices=["type", "date", "both"], default="both")
    p.add_argument("--dry-run", action="store_true", help="only show the plan")
    p.set_defaults(func=cmd_sort)

    args = parser.parse_args(argv)
    return args.func(args)
