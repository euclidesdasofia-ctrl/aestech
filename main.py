import ctypes, logging, queue, sys, threading, time
import config, commands, voice, ui

log = logging.getLogger("main")
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
SIM = {"sim", "confirmar", "yes", "confirm"}
CANCELAR = {"cancelar", "nao", "cancel", "no"}

def autostart(enable):
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enable:
            cmd = f'"{sys.executable}"'
            if not getattr(sys, "frozen", False):
                cmd += f' "{__file__}"'
            winreg.SetValueEx(key, "AESTECH", 0, winreg.REG_SZ, cmd)
        else:
            try:
                winreg.DeleteValue(key, "AESTECH")
            except FileNotFoundError:
                pass

def assistant(cfg, events):
    name = cfg["nome"]
    speaker = voice.Speaker()
    known = [False]

    def greet():
        import face
        if face.recognize(cfg["limite_rosto"]):
            known[0] = True
            speaker.say(f"Olá, {name}, seja bem-vindo. Eu sou seu assistente AESTECH.")

    threading.Thread(target=greet, daemon=True).start()
    commands.set_volume(cfg["volume"])

    active = None    # (idioma, prazo) depois da palavra de ativação
    pending = None   # [intenção, arg, idioma, prazo, confirmado]

    def say(pt, en, lang):
        speaker.say(pt if lang == "pt" else en, lang)

    for lang, text in voice.listen(cfg["idiomas"], speaker):
        now = time.time()
        if pending and now > pending[3]:
            intent, arg, plang, _, confirmed = pending
            pending = None
            events.put("idle")
            if confirmed:  # terminou a contagem sem cancelamento
                run_action(intent, arg, plang, say, events)
        elif active and now > active[1] and not speaker.busy.is_set():
            active = None
            events.put("idle")
        if not text:
            continue
        clean = commands.norm(text)

        if pending:
            if lang != pending[2]:
                continue
            if clean in CANCELAR:
                pending = None
                events.put("idle")
                say("Cancelado.", "Cancelled.", lang)
            elif clean in SIM and not pending[4]:
                pending[3], pending[4] = now + 10, True
                say("Executo em dez segundos. Diga cancelar para parar.",
                    "Running in ten seconds. Say cancel to stop.", lang)
            continue

        wake = commands.norm(cfg["wake"][lang])
        if clean == wake or clean.startswith(wake + " "):
            clean = clean[len(wake):].strip()
            active = (lang, now + 8)
            events.put("listening")
            if not clean:
                say("Sim?", "Yes?", lang)
                continue
        elif not active or active[0] != lang:
            continue

        intent, arg = commands.parse(clean, cfg)
        if not intent:
            continue  # ruído: continua à espera até expirar
        active = None
        events.put("processing")
        if intent in commands.PERIGOSOS:
            if cfg["exigir_rosto"] and not known[0]:
                say("Rosto não reconhecido.", "Face not recognized.", lang)
                events.put("idle")
                continue
            pending = [intent, arg, lang, now + 12, False]
            events.put("confirm")
            say(f"Tem certeza, {name}?", f"Are you sure, {name}?", lang)
            continue
        if intent in ("show", "hide"):
            events.put(intent)
        elif intent in ("time", "date"):
            speaker.say(commands.clock(intent, lang), lang)
        else:
            run_action(intent, arg, lang, say, events)
        events.put("idle")

def run_action(intent, arg, lang, say, events):
    log.info("ação=%s arg=%s", intent, arg)
    try:
        commands.execute(intent, arg)
        say("Feito, chefe.", "Done, boss.", lang)
    except Exception:
        log.exception("ação falhou")
        say("Não consegui executar.", "I could not do that.", lang)
        events.put("error")

def main():
    cfg = config.load()
    if "--install" in sys.argv: return autostart(True)
    if "--uninstall" in sys.argv: return autostart(False)
    if "--enroll" in sys.argv:
        import face
        msg = "Rosto cadastrado." if face.enroll() else "Cadastro não concluído."
        return ctypes.windll.user32.MessageBoxW(0, msg, "AESTECH", 0)
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "AESTECH_instance")
    if ctypes.windll.kernel32.GetLastError() == 183:  # já está aberto
        return
    events = queue.Queue()

    def worker():
        try:
            assistant(cfg, events)
        except Exception:
            log.exception("o assistente parou")
            events.put("error")  # círculo roxo: ver aestech.log

    threading.Thread(target=worker, daemon=True).start()
    ui.run(events)

if __name__ == "__main__":
    main()
