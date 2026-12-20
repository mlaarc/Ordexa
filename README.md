<p align="center">
  <img src="logo.png" alt="Ordexa Logo" width="120" />
</p>

<h1 align="center">Ordexa</h1>

<p align="center">
  Organizador de archivos <strong>One-Click</strong> para Windows. Ordena tu carpeta de Descargas en un segundo, sin procesos en segundo plano y leyendo el contenido interno de tus PDFs.
</p>

---

## Características
* **Sin consumo en segundo plano:** lo abres cuando lo necesitas, pulsas **Organizar ahora** y se cierra cuando quieras.
* **Clasificación inteligente de PDFs:** analiza el texto de las primeras páginas para detectar palabras clave (facturas, apuntes, contratos, etc.) aunque el archivo tenga un nombre genérico como `documento1.pdf`.
* **100% local y privado:** no envía ningún archivo ni dato a internet. Tu configuración se guarda en tu propio `config.json` junto al ejecutable.
* **Reglas personalizables desde la interfaz:** edita carpetas, páginas a leer, palabras clave y extensiones sin tocar el código.
* **Seguro con el sistema:** ignora archivos temporales de descarga (`.crdownload`, `.part`, `.tmp`) y archivos del sistema (`desktop.ini`, `thumbs.db`), y evita sobrescribir archivos duplicados renombrándolos automáticamente.

---

## Descarga rápida (sin instalar Python)
1. Ve a la sección de **[Releases](https://github.com/mlaarc/Ordexa/releases)**.
2. Descarga **`Ordexa.exe`** de la última versión.
3. Ejecútalo y pulsa **Organizar ahora** (la primera vez creará automáticamente un `config.json` genérico en esa misma carpeta).

> **Nota sobre Windows SmartScreen:** Al ser un ejecutable independiente sin firma digital de pago, Windows puede mostrar el aviso *"Windows protegió su PC"*. Pulsa **Más información → Ejecutar de todas formas**.

---

## Uso desde el código fuente

```bash
git clone [https://github.com/mlaarc/Ordexa.git](https://github.com/mlaarc/Ordexa.git)
cd Ordexa
pip install -r requirements.txt
python organizador_oneclick.pyw
```

### Compilar tu propio `.exe`

```bash
python -m PyInstaller --noconsole --onefile --icon=logo.ico --add-data "logo.ico;." --name "Ordexa" organizador_oneclick.pyw
```

El ejecutable final aparecerá en `dist/Ordexa.exe`.

---

## Estructura del proyecto
* `organizador_oneclick.pyw` — Código principal de la aplicación (Tkinter + `pypdf`).
* `logo.png` / `logo.ico` — Iconos de la aplicación y la ventana.
* `requirements.txt` — Dependencias (`pypdf`, `pyinstaller`).
* `config.json` — Se genera localmente al ejecutar la app (no incluido en el repo).

---

## Licencia
Distribuido bajo licencia **MIT**. Siéntete libre de usarlo, modificarlo y compartirlo.
