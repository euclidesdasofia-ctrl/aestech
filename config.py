import json, logging, os, sys
from pathlib import Path

APP_DIR = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
DATA_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "AESTECH"
DATA_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(filename=DATA_DIR / "aestech.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s")

DEFAULTS = {
    "nome": "Chefe Euclides",
    "idiomas": ["pt", "en"],
    # A palavra de ativação tem de existir no vocabulário do modelo Vosk.
    "wake": {"pt": "assistente", "en": "computer"},
    "volume": 80,
    "exigir_rosto": False,   # True: comandos perigosos só após reconhecer o rosto
    "limite_rosto": 65,      # LBPH: menor = mais rigoroso
    # nome falado -> processo (lista permitida)
    "programas": {"chrome": "chrome.exe", "navegador": "chrome.exe", "word": "winword.exe",
                  "excel": "excel.exe", "bloco de notas": "notepad.exe", "notepad": "notepad.exe",
                  "calculadora": "calc.exe", "calculator": "calc.exe"},
    "sites": {"google": "https://google.com", "youtube": "https://youtube.com"},
}

def load():
    path = DATA_DIR / "config.json"
    if not path.exists():
        path.write_text(json.dumps(DEFAULTS, indent=2, ensure_ascii=False), encoding="utf-8")
    try:
        return {**DEFAULTS, **json.loads(path.read_text(encoding="utf-8"))}
    except (OSError, ValueError):
        logging.exception("config.json inválido; a usar valores padrão")
        return dict(DEFAULTS)
