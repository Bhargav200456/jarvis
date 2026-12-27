import os
from pathlib import Path

# Apps that Windows can start by name.
BUILT_IN = {
    "notepad": "notepad",
    "calculator": "calc",
    "paint": "mspaint",
    "explorer": "explorer",
    "file explorer": "explorer",
    "task manager": "taskmgr",
    "settings": "ms-settings:",
    "command prompt": "cmd",
}


def _start_menu_shortcuts():
    shortcuts = {}

    for variable in ("PROGRAMDATA", "APPDATA"):
        root = os.getenv(variable)
        if not root:
            continue
        menu = Path(root) / "Microsoft" / "Windows" / "Start Menu" / "Programs"
        for link in menu.rglob("*.lnk"):
            if "uninstall" not in link.stem.lower():
                shortcuts[link.stem.lower()] = link

    return shortcuts


def open_app(name: str) -> str:
    """Open an installed application on this PC by its name, e.g. 'chrome'."""
    wanted = name.lower().strip()

    if not wanted:
        return "Which app should I open?"

    target = BUILT_IN.get(wanted)

    if not target:
        shortcuts = _start_menu_shortcuts()
        target = shortcuts.get(wanted)

        if not target:
            matches = [n for n in shortcuts if wanted in n]
            if matches:
                target = shortcuts[min(matches, key=len)]

    if not target:
        return f"I could not find an app called {name}."

    os.startfile(target)
    return f"Opening {name}."
