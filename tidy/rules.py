CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".heic", ".tiff"],
    "Videos": [".mp4", ".mkv", ".mov", ".avi", ".webm"],
    "Audio": [".mp3", ".wav", ".flac", ".ogg", ".m4a"],
    "Documents": [".pdf", ".doc", ".docx", ".odt", ".rtf", ".txt", ".md", ".epub"],
    "Spreadsheets": [".xls", ".xlsx", ".ods", ".csv"],
    "Presentations": [".ppt", ".pptx", ".odp", ".key"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
    "Installers": [".exe", ".msi", ".dmg", ".deb", ".rpm", ".apk", ".appimage"],
    "Code": [".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".yml", ".yaml", ".sh"],
}

OTHER = "Other"

_BY_EXT = {ext: name for name, exts in CATEGORIES.items() for ext in exts}


def category_for(filename):
    name = filename.lower()
    # .tar.gz and friends should go to archives, not "gz"
    if name.endswith((".tar.gz", ".tar.bz2", ".tar.xz")):
        return "Archives"
    dot = name.rfind(".")
    if dot <= 0:
        return OTHER
    return _BY_EXT.get(name[dot:], OTHER)
