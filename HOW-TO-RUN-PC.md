# How to run UrbanMine on a Windows PC

UrbanMine is a Python app (Streamlit). You don't need Node.js or npm.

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
git checkout all-frontend
```

## 3. Set up a virtual environment and install the packages

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell says running scripts is disabled, run this once, then activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 4. Start the app

```powershell
streamlit run app.py
```

Your browser opens at http://localhost:8501. To stop the app, press `Ctrl+C` in the PowerShell window.

Next time, you only need:

```powershell
cd D:\UltraMine
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

## 5. Check nothing is broken

```powershell
python -m pytest -q
```

## Using real prices

The app starts with **placeholder prices** and shows a yellow banner saying so. To use real field prices, save them as `data\price_list.csv` (same columns as `data\price_list_placeholder.csv`). The banner disappears on the next start. To add published brand and repair-chain prices:

```powershell
python scripts\reference_to_price_list.py --help
```

## Offline

Everything runs without internet once step 3 is done: fonts are bundled in `static\fonts`. Before the demo, turn Wi-Fi off and start the app once to be sure.

## Common problems

| Problem | Fix |
|---|---|
| `python` is not recognised | Reinstall Python with "Add python.exe to PATH" ticked, then open a new PowerShell |
| `streamlit` is not recognised | Activate the environment first: `.\.venv\Scripts\Activate.ps1` |
| Port 8501 already in use | `streamlit run app.py --server.port 8502` |
| Fonts look plain | Start the app from the project folder, so `static\fonts` is found |
