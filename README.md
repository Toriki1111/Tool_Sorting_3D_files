DOWNLOAD exe in Release section, thank you 

# 🚀 3D Asset Ingestion & Validation Pipeline

A lightweight, production-ready desktop GUI tool built with **PySide6** and **Python** designed for 3D Technical Artists and Developers. This tool automates the process of batch ingesting, validating, and organizing 3D assets (ZIPs, folders, or raw files) into clean, standardized directory structures without creating empty folder clutter.
---
## ✨ Key Features

* **Smart Lazy Directory Creation**: Dynamically creates subfolders (e.g., `Models`, `Textures`) only when corresponding files exist, eliminating "folder pollution".
* **Clean-Replace & Anti-Duplication**: Automatically replaces existing target folders upon re-run to ensure a single source of truth and save disk space.
* **Batch Drag & Drop**: Easily ingest multiple ZIP archives, folders, or individual asset files simultaneously.
* **UI Anti-Spam Control**: Temporarily disables execution buttons during processing and clears the queue automatically to prevent duplicate execution.
* **Security & Isolation**: Identifies potentially harmful executables (`.exe`, `.bat`, etc.) and automatically quarantines them into an `Others/` folder with detailed log warnings.
* **Native Taskbar & App Icon**: Embedded Windows `AppUserModelID` support ensuring proper taskbar branding when running both as a script and as a standalone `.exe`.
* **Stand-Alone Binary**: Fully packable into a single `.exe` file for easy distribution to non-technical team members (no Python installation required).

---

## ⚠️ Known Limitations & Considerations

While this tool handles day-to-day 3D asset processing efficiently, users should keep the following limitations in mind:

* **Windows-Centric Shell ID**: The taskbar icon fix utilizes `ctypes.windll`, which is exclusive to Windows OS. Running this GUI on macOS/Linux will safely bypass this feature, but window taskbar integration differs.
* **Single-Threaded Extraction**: Extracting extremely large nested ZIP archives (multi-gigabytes) may briefly freeze the GUI thread if handled sequentially without worker threads.
* **Rule-Based Extensions**: Asset classification relies on file extensions (e.g., `.obj`, `.fbx`, `.png`, `.tga`). Unrecognized proprietary formats will fall back to the default/quarantine folder unless updated in `asset_pipeline.py`.
* **Standalone Executable Size**: Due to bundled GUI dependencies (PySide6) and C-extensions, the compiled `.exe` binary is relatively large (~60MB–100MB) compared to a pure CLI script.

---

## 📂 Project Structure

```text
├── asset_pipeline.py    # Core backend logic (Asset sorting & validation)
├── Tool_UI.py           # PySide6 Desktop GUI application
├── icon.ico             # Application window & taskbar icon
├── requirements.txt     # Python dependencies
├── .gitignore           # Git ignore rules
└── README.md            # Project documentation

```
🛠️ Installation & Local Setup
Prerequisites
Python 3.10+ installed on your system.

Setup Instructions
Clone the repository:

Bash
git clone [https://github.com/your-username/3d-asset-pipeline.git](https://github.com/your-username/3d-asset-pipeline.git)
cd 3d-asset-pipeline
Create and activate a virtual environment:

Bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
Install dependencies:

Bash
pip install -r requirements.txt
Run the Application:

Bash
python Tool_UI.py
📦 Building Standalone Executable (.exe)
To compile the application into a single, portable .exe file for Windows distribution without unnecessary dependencies:

Bash
python -m PyInstaller --name="AssetPipeline" --noconsole --onefile --icon="icon.ico" --add-data "icon.ico;." --exclude-module "PySide6.QtWebEngine" --exclude-module "PySide6.QtWebEngineCore" --exclude-module "PySide6.QtWebEngineWidgets" --exclude-module "PySide6.Qt3D" --exclude-module "PySide6.QtQuick" --exclude-module "PySide6.QtQml" --exclude-module "PySide6.QtMultimedia" --exclude-module "PySide6.QtVirtualKeyboard" --exclude-module "scipy" --exclude-module "matplotlib" --exclude-module "tkinter" Tool_UI.py
The compiled binary will be generated inside the dist/ directory as AssetPipeline.exe. You can safely move or distribute this single executable anywhere.

🤝 Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the issues page or submit a pull request.
