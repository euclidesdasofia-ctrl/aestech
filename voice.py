"""Microfone contínuo, Vosk (offline) e voz SAPI5."""
import json, logging, queue, threading, time
from config import APP_DIR

log = logging.getLogger("voice")

class Speaker:
    def __init__(self):
        self.q = queue.Queue()
        self.busy = threading.Event()
        threading.Thread(target=self._run, daemon=True).start()

    def say(self, text, lang="pt"):
        self.busy.set()
        self.q.put((text, lang))

    def _run(self):
        import pythoncom, win32com.client
        pythoncom.CoInitialize()
        voice = win32com.client.Dispatch("SAPI.SpVoice")
        while True:
            text, lang = self.q.get()
            try:
                found = voice.GetVoices("Language=" + ("416" if lang == "pt" else "409"))
                if found.Count:
                    voice.Voice = found.Item(0)
                voice.Speak(text)
            except Exception:
                log.exception("falha na síntese de voz")
            time.sleep(0.4)  # evita ouvir o próprio eco
            if self.q.empty():
                self.busy.clear()

def listen(languages, speaker):
    """Gera (idioma, frase). O áudio captado enquanto o assistente fala é descartado."""
    import sounddevice as sd
    from vosk import Model, KaldiRecognizer
    recs = {l: KaldiRecognizer(Model(str(APP_DIR / "models" / l)), 16000) for l in languages}
    audio = queue.Queue(maxsize=50)

    def callback(data, frames, t, status):
        if not speaker.busy.is_set() and not audio.full():
            audio.put(bytes(data))

    with sd.RawInputStream(samplerate=16000, blocksize=4000, dtype="int16",
                           channels=1, callback=callback):
        while True:
            try:
                data = audio.get(timeout=0.5)
            except queue.Empty:
                yield None, None   # permite tratar temporizadores
                continue
            for lang, rec in recs.items():
                if rec.AcceptWaveform(data):
                    text = json.loads(rec.Result()).get("text", "")
                    if text:
                        yield lang, text
            yield None, None
