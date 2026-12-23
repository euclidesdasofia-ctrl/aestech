"""Janela flutuante: círculo pulsante com microfone."""
import math, queue, tkinter as tk

CORES = {"idle": "#3b4a6b", "listening": "#00d4ff", "processing": "#ffb020",
         "confirm": "#ff4d5e", "error": "#8a2be2"}
CHAVE = "#010203"  # cor tornada transparente

def run(events):
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-transparentcolor", CHAVE)
    x, y = (root.winfo_screenwidth() - 160) // 2, (root.winfo_screenheight() - 160) // 2
    root.geometry(f"160x160+{x}+{y}")
    c = tk.Canvas(root, width=160, height=160, bg=CHAVE, highlightthickness=0)
    c.pack()
    state, t, drag = ["idle"], [0.0], [0, 0]

    def draw():
        while not events.empty():
            ev = events.get()
            if ev == "hide": root.withdraw()
            elif ev == "show": root.deiconify()
            elif ev == "quit": return root.destroy()
            else: state[0] = ev
        t[0] += 0.05 if state[0] == "idle" else 0.2
        color, pulse = CORES[state[0]], 6 * (1 + math.sin(t[0]))
        c.delete("all")
        r = 52 + pulse
        c.create_oval(80-r, 80-r, 80+r, 80+r, outline=color, width=2)
        c.create_oval(30, 30, 130, 130, fill="#101522", outline=color, width=4)
        c.create_line(80, 62, 80, 84, width=20, fill=color, capstyle="round")
        c.create_arc(60, 62, 100, 102, start=180, extent=180, style="arc", outline=color, width=4)
        c.create_line(80, 102, 80, 114, width=4, fill=color)
        root.after(40, draw)

    menu = tk.Menu(root, tearoff=0)
    menu.add_command(label="Ocultar (diga: assistente, mostrar)", command=root.withdraw)
    menu.add_command(label="Sair", command=root.destroy)
    c.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))
    c.bind("<Button-1>", lambda e: drag.__setitem__(slice(None), [e.x, e.y]))
    c.bind("<B1-Motion>", lambda e: root.geometry(f"+{e.x_root-drag[0]}+{e.y_root-drag[1]}"))
    draw()
    root.mainloop()
