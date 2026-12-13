# How to run UrbanMine on a Windows PC

UrbanMine is a Python app: a small local server (`server.py`) that serves a plain HTML, CSS and JavaScript page.
You don't need Node.js or npm.

## 1. Install once

- **Python 3.11 or newer** from https://www.python.org/downloads/ . On the first installer screen, tick **"Add python.exe to PATH"**.
- **Git** from https://git-scm.com/download/win

Check both in a new PowerShell window:

```powershell
python --version
git --version
```

## 2. Get the code

```powershell
cd D:\
git clone https://github.com/NDS50/UltraMine.git
cd UltraMine
git checkout main
```

## 3. Set up a virtual environment and install the packages

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If you set this up before 13 Dec 2026, run the last line again: the new screen needs FastAPI and uvicorn.

If PowerShell says running scripts is disabled, run this once, then activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 4. Start the app

```powershell
python server.py
```

Then open http://localhost:8000 in a browser. For the demo, open http://localhost:8000/#/check to go straight to
the tool. To stop the app, press `Ctrl+C` in the PowerShell window.

Next time, you only need:

```powershell
cd D:\UltraMine
.\.venv\Scripts\Activate.ps1
python server.py
```

The earlier Streamlit screen still works as a fallback: `streamlit run app.py` (http://localhost:8501).

## 5. Check nothing is broken

```powershell
python -m pytest -q
```

## Using real prices

The app starts with **placeholder prices** and shows a pink "Placeholder prices" banner saying so. To use real field
prices, save them as `data\price_list.csv` (same columns as `data\price_list_placeholder.csv`). The banner disappears
when you reload the page; there's no need to restart. To add published brand and repair-chain prices:

```powershell
python scripts\reference_to_price_list.py --help
```

## Offline

Everything runs without internet once step 3 is done: fonts are bundled in `static\fonts` and the page loads
nothing from anywhere else. Before the demo, turn Wi-Fi off and start the app once to be sure.

## Common problems

| Problem | Fix |
|---|---|
| `python` is not recognised | Reinstall Python with "Add python.exe to PATH" ticked, then open a new PowerShell |
| `No module named 'fastapi'` | Activate the environment and run `python -m pip install -r requirements.txt` again |
| Port 8000 already in use | `python server.py --port 8001`, then open http://localhost:8001 |
| Open it on a phone on the same Wi-Fi | `python server.py --host 0.0.0.0`, then open `http://<this PC's IP address>:8000` on the phone |
| "Can't reach the UrbanMine server" on the page | The server stopped: start `python server.py` again and reload |
| Changed `ui\text.py` but the page didn't change | Restart the server: screen text is read when it starts |
