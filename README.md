<p align="center">
  <img src="logo.png" alt="Ordexa Logo" width="120" />
</p>

<h1 align="center">Ordexa</h1>

<p align="center">
  A lightweight <strong>One-Click</strong> file organizer for Windows. Clean up your Downloads folder in a second with zero background processes and built-in PDF content scanning.
</p>

---

## Features
* **No background resource usage:** open it when you need it, click **Organizar ahora**, and you're done.
* **Smart PDF classification:** scans the text of the first few pages to match keywords (invoices, notes, contracts, etc.) even if the filename is generic like `document1.pdf`.
* **100% local & private:** no files or data ever leave your machine. Your rules live in a local `config.json` right next to the executable.
* **Customizable via GUI:** edit source/destination folders, PDF page depth, keyword rules, and file extensions without touching any code.
* **System-safe:** ignores temporary downloads (`.crdownload`, `.part`, `.tmp`) and OS metadata files (`desktop.ini`, `thumbs.db`), and automatically renames duplicates instead of overwriting them.

---

## Quick Download (No Python required)
1. Go to the **[Releases](https://github.com/mlaarc/Ordexa/releases)** section.
2. Download **`Ordexa.exe`** from the latest release.
3. Run it and click **Organizar ahora** (on first launch, a generic `config.json` is automatically generated in the same folder).

> **Windows SmartScreen Note:** Since this is an unsigned indie executable, Windows may show *"Windows protected your PC"*. Click **More info → Run anyway**.

---

## Run from Source

```bash
git clone [https://github.com/mlaarc/Ordexa.git](https://github.com/mlaarc/Ordexa.git)
cd Ordexa
pip install -r requirements.txt
python organizador_oneclick.pyw
```

### Build your own `.exe`

```bash
python -m PyInstaller --noconsole --onefile --icon=logo.ico --add-data "logo.ico;." --name "Ordexa" organizador_oneclick.pyw
```

The compiled executable will be generated in `dist/Ordexa.exe`.

---

## Project Structure
* `organizador_oneclick.pyw` — Main application code (Tkinter + `pypdf`).
* `logo.png` / `logo.ico` — App and window icons.
* `requirements.txt` — Dependencies (`pypdf`, `pyinstaller`).
* `config.json` — Generated locally at runtime (not included in the repo).

---

## License
Distributed under the **MIT License**. Feel free to use, modify, and share it.
