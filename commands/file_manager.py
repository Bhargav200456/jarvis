import os
from pathlib import Path

FOLDERS = ("desktop", "documents", "downloads", "pictures", "music", "videos")

# Opening these would run code, so they are refused.
BLOCKED = {
    ".exe", ".bat", ".cmd", ".com", ".scr", ".msi", ".ps1", ".vbs", ".js",
    ".jse", ".wsf", ".hta", ".reg", ".lnk", ".jar", ".py", ".pyw", ".url",
}


def _folder(name):
    name = name.lower().strip()

    if name not in FOLDERS:
        return None

    home = Path.home()
    plain = home / name.title()
    onedrive = home / "OneDrive" / name.title()
    return onedrive if onedrive.is_dir() else plain


def open_folder(name: str) -> str:
    """Open one of: desktop, documents, downloads, pictures, music, videos."""
    folder = _folder(name)

    if not folder or not folder.is_dir():
        return f"I can't open a folder called {name}."

    os.startfile(folder)
    return f"Opening {name}."


def list_files(folder: str) -> str:
    """List the newest files in desktop, documents, downloads, etc."""
    path = _folder(folder)

    if not path or not path.is_dir():
        return f"I can't read a folder called {folder}."

    files = sorted(
        (p for p in path.iterdir() if p.is_file() and not p.name.startswith(".")),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )[:10]

    if not files:
        return f"{folder} has no files."

    return f"Newest files in {folder}: " + ", ".join(p.name for p in files)


def open_file(filename: str, folder: str) -> str:
    """Open a document, picture or media file from one of the user folders."""
    path = _folder(folder)

    if not path or not path.is_dir():
        return f"I can't read a folder called {folder}."

    wanted = filename.lower().strip()
    matches = [
        p for p in path.iterdir()
        if p.is_file() and wanted and wanted in p.name.lower()
    ]

    if not matches:
        return f"No file matching {filename} in {folder}."

    target = min(matches, key=lambda p: len(p.name))

    if target.suffix.lower() in BLOCKED:
        return f"{target.name} can run code, so I will not open it."

    os.startfile(target)
    return f"Opening {target.name}."
