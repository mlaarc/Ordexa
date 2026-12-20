import json
import logging
import shutil
import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from pypdf import PdfReader


# Return the directory where the executable or script resides
def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        # Running as a compiled PyInstaller executable
        return Path(sys.executable).resolve().parent
    # Running as a standard Python script
    return Path(__file__).resolve().parent


# Return the directory containing bundled resources (e.g., icons)
def get_resource_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        # PyInstaller extracts bundled data files to _MEIPASS at runtime
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


# Core file and resource paths
BASE_DIR = get_base_dir()
RESOURCE_DIR = get_resource_dir()
RUTA_CONFIG = BASE_DIR / "config.json"
RUTA_LOG = BASE_DIR / "organizador.log"
RUTA_ICONO_VENTANA = RESOURCE_DIR / "logo.ico"

# System and temporary files to skip during organization
ARCHIVOS_IGNORADOS = {"desktop.ini", "thumbs.db", ".ds_store"}
EXTENSIONES_TEMPORALES = {".crdownload", ".part", ".tmp"}

# Default generic configuration generated on first run if config.json is missing
CONFIG_POR_DEFECTO = {
    "carpeta_origen": "~/Downloads",
    "carpeta_destino_base": "~/Downloads/Organizado",
    "leer_contenido_pdf": True,
    "paginas_pdf_a_leer": 2,
    "reglas_palabras_clave": {
        "Facturas_y_Docs": [
            "factura",
            "recibo",
            "nomina",
            "extracto",
            "ticket",
            "presupuesto",
        ],
        "Estudios": [
            "apuntes",
            "examen",
            "practica",
            "tema",
            "ejercicio",
            "universidad",
        ],
        "Trabajo": [
            "contrato",
            "informe",
            "proyecto",
            "curriculum",
            "cv",
        ],
    },
    "reglas_extensiones": {
        "PDFs": [".pdf"],
        "Imagenes": [".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"],
        "Comprimidos": [".zip", ".rar", ".7z", ".tar", ".gz"],
        "Instaladores": [".exe", ".msi"],
        "Documentos": [".docx", ".xlsx", ".pptx", ".csv", ".txt", ".md"],
        "Codigo": [".py", ".cpp", ".h", ".qml", ".json", ".sql", ".ipynb"],
    },
}

# Configure file logging next to the executable/script
logging.basicConfig(
    filename=str(RUTA_LOG),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8",
)


# Load config.json from disk, or create it with defaults if missing
def cargar_config() -> dict:
    if not RUTA_CONFIG.exists():
        guardar_config(CONFIG_POR_DEFECTO)
        # Return a deep copy to avoid mutating the default dictionary
        return json.loads(json.dumps(CONFIG_POR_DEFECTO))
    try:
        with RUTA_CONFIG.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Error leyendo config.json: {e}")
        return json.loads(json.dumps(CONFIG_POR_DEFECTO))


# Save the configuration dictionary to config.json
def guardar_config(config: dict) -> None:
    with RUTA_CONFIG.open("w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


# Expand '~' to the user's home directory and return a resolved Path
def expandir_ruta(ruta_str: str) -> Path:
    return Path(ruta_str).expanduser().resolve()


# Extract lowercase text from the first max_paginas pages of a PDF
def extraer_texto_pdf(ruta_pdf: Path, max_paginas: int = 2) -> str:
    texto = []
    try:
        reader = PdfReader(str(ruta_pdf))
        for page in reader.pages[:max_paginas]:
            contenido = page.extract_text()
            if contenido:
                texto.append(contenido)
    except Exception as e:
        logging.warning(f"No se pudo leer PDF {ruta_pdf.name}: {e}")
    return " ".join(texto).lower()


# Determine the target subfolder name for a given file based on rules
def determinar_destino(archivo: Path, config: dict) -> str:
    nombre_lower = archivo.name.lower()
    ext_lower = archivo.suffix.lower()
    reglas_kw = config.get("reglas_palabras_clave", {})
    reglas_ext = config.get("reglas_extensiones", {})

    # 1. Check keyword rules against the file name
    for categoria, palabras in reglas_kw.items():
        if any(p.lower() in nombre_lower for p in palabras if p.strip()):
            return categoria

    # 2. If it's a PDF and content scanning is enabled, check keyword rules inside text
    if ext_lower == ".pdf" and config.get("leer_contenido_pdf", True):
        max_pag = int(config.get("paginas_pdf_a_leer", 2))
        texto_pdf = extraer_texto_pdf(archivo, max_pag)
        if texto_pdf:
            for categoria, palabras in reglas_kw.items():
                if any(p.lower() in texto_pdf for p in palabras if p.strip()):
                    return categoria

    # 3. Fallback to file extension rules
    for categoria, extensiones in reglas_ext.items():
        if ext_lower in [e.lower() for e in extensiones]:
            return categoria

    # 4. Default category when no rule matches
    return "Otros"


# Ensure the destination path does not overwrite an existing file by appending a counter
def ruta_sin_colision(destino: Path) -> Path:
    if not destino.exists():
        return destino
    contador = 1
    while True:
        candidato = destino.with_name(f"{destino.stem}_{contador}{destino.suffix}")
        if not candidato.exists():
            return candidato
        contador += 1


# Scan the source folder and move files into categorized destination subfolders
def organizar_carpeta(config: dict) -> tuple[int, int]:
    origen = expandir_ruta(config.get("carpeta_origen", "~/Downloads"))
    destino_base = expandir_ruta(
        config.get("carpeta_destino_base", "~/Downloads/Organizado")
    )

    if not origen.exists():
        raise FileNotFoundError(f"La carpeta origen no existe:\n{origen}")

    movidos = 0
    errores = 0
    propio_exe = Path(sys.executable).resolve() if getattr(sys, "frozen", False) else None

    for item in origen.iterdir():
        # Skip directories
        if not item.is_file():
            continue
        # Skip OS metadata files and incomplete browser downloads
        if item.name.lower() in ARCHIVOS_IGNORADOS:
            continue
        if item.suffix.lower() in EXTENSIONES_TEMPORALES:
            continue
        # Never move the running executable, config file, or log file
        if propio_exe and item.resolve() == propio_exe:
            continue
        if item.resolve() in {RUTA_CONFIG.resolve(), RUTA_LOG.resolve()}:
            continue

        try:
            categoria = determinar_destino(item, config)
            carpeta_cat = destino_base / categoria
            carpeta_cat.mkdir(parents=True, exist_ok=True)
            destino_final = ruta_sin_colision(carpeta_cat / item.name)
            shutil.move(str(item), str(destino_final))
            logging.info(f"Movido: {item.name} -> {destino_final}")
            movidos += 1
        except Exception as e:
            logging.error(f"Error moviendo {item.name}: {e}")
            errores += 1

    return movidos, errores


# Modal window allowing users to edit paths, PDF settings, and JSON rules
class VentanaConfig(tk.Toplevel):
    def __init__(self, master: tk.Tk, config: dict, on_save):
        super().__init__(master)
        self.title("Configuración - Ordexa")
        self.geometry("560x520")
        self.resizable(False, False)
        self.config_actual = config
        self.on_save = on_save
        # Keep the dialog on top of the main window and block interaction behind it
        self.transient(master)
        self.grab_set()

        frame = ttk.Frame(self, padding=14)
        frame.pack(fill="both", expand=True)

        # Source folder selector
        ttk.Label(frame, text="Carpeta origen:").grid(row=0, column=0, sticky="w")
        self.var_origen = tk.StringVar(value=config.get("carpeta_origen", "~/Downloads"))
        ttk.Entry(frame, textvariable=self.var_origen, width=48).grid(row=1, column=0, sticky="ew", pady=(2, 8))
        ttk.Button(frame, text="Examinar...", command=self._elegir_origen).grid(row=1, column=1, padx=(6, 0), pady=(2, 8))

        # Base destination folder selector
        ttk.Label(frame, text="Carpeta destino base:").grid(row=2, column=0, sticky="w")
        self.var_destino = tk.StringVar(value=config.get("carpeta_destino_base", "~/Downloads/Organizado"))
        ttk.Entry(frame, textvariable=self.var_destino, width=48).grid(row=3, column=0, sticky="ew", pady=(2, 8))
        ttk.Button(frame, text="Examinar...", command=self._elegir_destino).grid(row=3, column=1, padx=(6, 0), pady=(2, 8))

        # PDF content reading options
        opts = ttk.Frame(frame)
        opts.grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 8))
        self.var_leer_pdf = tk.BooleanVar(value=config.get("leer_contenido_pdf", True))
        ttk.Checkbutton(opts, text="Leer contenido de PDFs", variable=self.var_leer_pdf).pack(side="left")
        ttk.Label(opts, text="   Páginas:").pack(side="left")
        self.var_paginas = tk.IntVar(value=int(config.get("paginas_pdf_a_leer", 2)))
        ttk.Spinbox(opts, from_=1, to=20, textvariable=self.var_paginas, width=4).pack(side="left", padx=(4, 0))

        # Keyword rules JSON editor
        ttk.Label(frame, text="Reglas por palabras clave (JSON):").grid(row=5, column=0, sticky="w")
        self.txt_kw = tk.Text(frame, height=10, width=64, font=("Consolas", 9))
        self.txt_kw.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(2, 8))
        self.txt_kw.insert("1.0", json.dumps(config.get("reglas_palabras_clave", {}), indent=2, ensure_ascii=False))

        # File extension rules JSON editor
        ttk.Label(frame, text="Reglas por extensiones (JSON):").grid(row=7, column=0, sticky="w")
        self.txt_ext = tk.Text(frame, height=8, width=64, font=("Consolas", 9))
        self.txt_ext.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(2, 10))
        self.txt_ext.insert("1.0", json.dumps(config.get("reglas_extensiones", {}), indent=2, ensure_ascii=False))

        # Action buttons
        btns = ttk.Frame(frame)
        btns.grid(row=9, column=0, columnspan=2, sticky="e")
        ttk.Button(btns, text="Cancelar", command=self.destroy).pack(side="right", padx=(6, 0))
        ttk.Button(btns, text="Guardar", command=self._guardar).pack(side="right")

        frame.columnconfigure(0, weight=1)

    # Open a directory picker for the source folder
    def _elegir_origen(self):
        carpeta = filedialog.askdirectory(initialdir=str(expandir_ruta(self.var_origen.get())))
        if carpeta:
            self.var_origen.set(carpeta)

    # Open a directory picker for the base destination folder
    def _elegir_destino(self):
        carpeta = filedialog.askdirectory(initialdir=str(expandir_ruta(self.var_destino.get())))
        if carpeta:
            self.var_destino.set(carpeta)

    # Validate JSON rules, persist config.json, and notify the main window
    def _guardar(self):
        try:
            reglas_kw = json.loads(self.txt_kw.get("1.0", "end").strip())
            reglas_ext = json.loads(self.txt_ext.get("1.0", "end").strip())
        except json.JSONDecodeError as e:
            messagebox.showerror("JSON inválido", f"Revisa el formato de las reglas:\n{e}", parent=self)
            return

        nueva_config = {
            "carpeta_origen": self.var_origen.get().strip(),
            "carpeta_destino_base": self.var_destino.get().strip(),
            "leer_contenido_pdf": bool(self.var_leer_pdf.get()),
            "paginas_pdf_a_leer": int(self.var_paginas.get()),
            "reglas_palabras_clave": reglas_kw,
            "reglas_extensiones": reglas_ext,
        }
        guardar_config(nueva_config)
        self.on_save(nueva_config)
        self.destroy()


# Initialize and launch the main Ordexa GUI window
def main():
    config = cargar_config()

    root = tk.Tk()
    root.title("Ordexa")
    root.geometry("360x185")
    root.resizable(False, False)

    # Apply the window icon to both the main window and child dialogs
    if RUTA_ICONO_VENTANA.exists():
        root.iconbitmap(default=str(RUTA_ICONO_VENTANA))

    frame = ttk.Frame(root, padding=18)
    frame.pack(fill="both", expand=True)

    ttk.Label(frame, text="Ordexa", font=("Segoe UI", 14, "bold")).pack(anchor="center")
    lbl_origen = ttk.Label(
        frame,
        text=f"Origen: {config.get('carpeta_origen', '~/Downloads')}",
        font=("Segoe UI", 9),
    )
    lbl_origen.pack(pady=(6, 14))

    # Callback to refresh active settings and UI label after saving
    def actualizar_config(nueva: dict):
        nonlocal config
        config = nueva
        lbl_origen.config(text=f"Origen: {config.get('carpeta_origen', '~/Downloads')}")

    # Run the file organizer and display a summary popup
    def ejecutar_organizacion():
        try:
            movidos, errores = organizar_carpeta(config)
            if errores == 0:
                messagebox.showinfo(
                    "Ordexa",
                    f"Listo. Se organizaron {movidos} archivo(s).",
                    parent=root,
                )
            else:
                messagebox.showwarning(
                    "Ordexa",
                    f"Organizados: {movidos}\nErrores: {errores}\nRevisa organizador.log",
                    parent=root,
                )
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=root)

    # Main action buttons
    btns = ttk.Frame(frame)
    btns.pack(fill="x", pady=(4, 0))

    ttk.Button(btns, text="Organizar ahora", command=ejecutar_organizacion).pack(fill="x", pady=(0, 6))
    ttk.Button(
        btns,
        text="Configurar...",
        command=lambda: VentanaConfig(root, config, actualizar_config),
    ).pack(fill="x")

    root.mainloop()


if __name__ == "__main__":
    main()