import re


def normalize(text):
    """Lower-case, trim, and drop trailing punctuation."""
    return re.sub(r"\s+", " ", text.lower()).strip(" .!?,")


def speakable(text):
    """Remove markdown symbols that sound wrong when read aloud."""
    return re.sub(r"[*_`#]+", "", text).strip()
