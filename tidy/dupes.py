import hashlib
from collections import defaultdict

CHUNK = 1024 * 1024


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(CHUNK)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def find_duplicates(files):
    """Groups of same files. First file in a group is the one we keep (the oldest)."""
    # hashing everything is slow, so only files with the same size get hashed
    by_size = defaultdict(list)
    for info in files:
        if info.size > 0:
            by_size[info.size].append(info)

    groups = []
    for same_size in by_size.values():
        if len(same_size) < 2:
            continue
        by_hash = defaultdict(list)
        for info in same_size:
            by_hash[file_hash(info.path)].append(info)
        for group in by_hash.values():
            if len(group) > 1:
                # same time is common after copying, then keep the shorter name,
                # so "photo.jpg" stays and "photo (1).jpg" goes
                group.sort(key=lambda i: (i.mtime, len(i.path.name), i.path.name))
                groups.append(group)
    groups.sort(key=lambda g: g[0].path.name)
    return groups
