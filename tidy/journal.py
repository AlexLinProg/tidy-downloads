import json
from datetime import datetime
from pathlib import Path

JOURNAL_DIR = ".tidy"


def journal_path(folder):
    return Path(folder) / JOURNAL_DIR / "last.json"


def save(folder, done):
    """done - list of (src, dst) that were really moved"""
    path = journal_path(folder)
    path.parent.mkdir(exist_ok=True)
    data = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "moves": [[str(src.relative_to(folder)), str(dst.relative_to(folder))] for src, dst in done],
    }
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def load(folder):
    path = journal_path(folder)
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    folder = Path(folder)
    data["moves"] = [(folder / src, folder / dst) for src, dst in data["moves"]]
    return data


def clear(folder):
    journal_path(folder).unlink(missing_ok=True)
