$ErrorActionPreference = "Stop"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m compileall -q main.py assistant.py system_ops.py
python -m PyInstaller --noconfirm --clean --windowed --onefile --name SHEHARYAR-JARVIS-AI-59-KING main.py
