import logging

from utils.constants import LOG_DIR


def get_logger(name="jarvis"):
    root = logging.getLogger("jarvis")

    if not root.handlers:
        LOG_DIR.mkdir(exist_ok=True)
        formatter = logging.Formatter(
            "%(asctime)s %(levelname)s %(name)s: %(message)s"
        )

        for filename, level in (
            ("jarvis.log", logging.INFO),
            ("error.log", logging.ERROR),
        ):
            handler = logging.FileHandler(LOG_DIR / filename, encoding="utf-8")
            handler.setLevel(level)
            handler.setFormatter(formatter)
            root.addHandler(handler)

        root.setLevel(logging.INFO)

    return root if name == "jarvis" else root.getChild(name)
