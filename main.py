import sys

from core.assistant import Assistant

if __name__ == "__main__":
    Assistant(text_mode="--text" in sys.argv).start()
