# JARVIS

Windows voice assistant. Say "Jarvis" or "Friday", then a command.

## Setup

```powershell
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
copy .env.example .env      # then fill in GEMINI_API_KEY and DB_PASSWORD
.\venv\Scripts\python -m memory.db
.\venv\Scripts\python gui.py           # window
.\venv\Scripts\python main.py          # voice
.\venv\Scripts\python main.py --text   # typing
```

PostgreSQL must be running.

## Built-in commands (no AI needed)

- `remember gym is 7 AM`, `what is gym`, `forget gym`
- `what time is it`, `what's the date`, `system status`
- `open chrome`, `open downloads`, `list downloads`, `open youtube`
- `search for ...`, `play ...`
- `volume 40`, `volume up`, `mute`
- `take a screenshot`, `note buy milk`, `read my notes`
- `exit`

Anything else goes to the AI, which can use the same commands. Set
`AI_PROVIDER` in `.env` to `ollama` (local Llama, after
`ollama pull llama3.2:3b`) or `gemini`.

## Privacy

Speech is transcribed by Google's web speech service. Requests sent to Gemini
include your saved memories and recent conversation; on the free tier Google may
use that data to improve its products, so don't store secrets.

## Tests

```powershell
.\venv\Scripts\python -m unittest discover tests
```
