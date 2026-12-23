"""Interpretação de comandos e ações no Windows. Nunca usa shell=True."""
import ctypes, os, subprocess, unicodedata, webbrowser
from datetime import datetime

PERIGOSOS = {"shutdown", "restart", "close_all"}

def norm(text):
    text = unicodedata.normalize("NFD", text.lower())
    return " ".join("".join(c for c in text if unicodedata.category(c) != "Mn").split())

FIXOS = {
    "shutdown": ["desligar o computador", "desligar computador", "shutdown", "shut down"],
    "restart": ["reiniciar", "reiniciar o computador", "restart", "restart the computer"],
    "close_all": ["fechar todos os programas", "fechar tudo", "close all programs", "close all"],
    "time": ["que horas sao", "horas", "what time is it"],
    "date": ["que dia e hoje", "data", "what day is it"],
    "vol_up": ["aumentar volume", "aumentar o volume", "volume up"],
    "vol_down": ["baixar volume", "baixar o volume", "diminuir volume", "volume down"],
    "show": ["mostrar", "show"],
    "hide": ["esconder", "ocultar", "hide"],
}

def parse(text, cfg):
    """Devolve (intenção, argumento). Exige a frase exata, para evitar acidentes."""
    text = norm(text)
    for intent, phrases in FIXOS.items():
        if text in phrases:
            return intent, None
    for intent, verbs, table in (("close", ("fechar", "close"), "programas"),
                                 ("open", ("abrir", "open"), "programas"),
                                 ("open", ("abrir", "open"), "sites")):
        verb, _, rest = text.partition(" ")
        for article in ("o programa ", "o ", "a ", "the "):
            rest = rest.removeprefix(article)
        items = {norm(k): v for k, v in cfg[table].items()}
        if verb in verbs and rest in items:
            return intent, items[rest]
    return None, None

def _key(code, times=1):
    for _ in range(times):
        ctypes.windll.user32.keybd_event(code, 0, 0, 0)
        ctypes.windll.user32.keybd_event(code, 0, 2, 0)

def set_volume(percent):
    _key(0xAE, 50)                                   # baixa até zero
    _key(0xAF, max(0, min(100, int(percent))) // 2)  # cada toque = 2%

def close_all():
    """Pede o fecho de cada janela (WM_CLOSE); as apps podem pedir para guardar."""
    user32 = ctypes.windll.user32
    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def each(hwnd, _):
        hwnd = ctypes.c_void_p(hwnd)
        cls = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, cls, 256)
        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if (user32.IsWindowVisible(hwnd) and user32.GetWindowTextLengthW(hwnd)
                and pid.value != os.getpid()
                and cls.value not in ("Progman", "WorkerW", "Shell_TrayWnd")):
            user32.PostMessageW(hwnd, 0x0010, 0, 0)
        return True
    user32.EnumWindows(each, 0)

def execute(intent, arg):
    if intent in ("shutdown", "restart"):
        # /t 0 sem /f: não força o fecho de trabalho por guardar
        subprocess.run(["shutdown", "/s" if intent == "shutdown" else "/r", "/t", "0"], check=True)
    elif intent == "close_all":
        close_all()
    elif intent == "close":
        # sem /F: fecho normal
        subprocess.run(["taskkill", "/IM", arg], check=True, creationflags=0x08000000)
    elif intent == "open":
        if arg.startswith("https://"):
            webbrowser.open(arg)
        else:
            os.startfile(arg)
    elif intent in ("vol_up", "vol_down"):
        _key(0xAF if intent == "vol_up" else 0xAE, 5)

def clock(intent, lang):
    now = datetime.now()
    if intent == "time":
        return now.strftime("São %H:%M" if lang == "pt" else "It is %H:%M")
    return now.strftime("Hoje é %d/%m/%Y" if lang == "pt" else "Today is %d/%m/%Y")
