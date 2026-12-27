"""The JARVIS desktop window."""

import math
import queue
import tkinter as tk

import psutil

from ui.worker import Worker

BG = "#070b14"
PANEL = "#0e1626"
TEXT = "#d7e3f4"
MUTED = "#6b7c99"
ACCENTS = {"jarvis": "#27d3ff", "friday": "#ff9d3c"}

# state: (caption, animation speed, pulse size)
STATES = {
    "starting": ("STARTING", 1.0, 2),
    "idle": ("READY", 0.5, 2),
    "waiting": ("SAY 'JARVIS' OR 'FRIDAY'", 1.0, 4),
    "listening": ("LISTENING", 3.0, 12),
    "thinking": ("THINKING", 6.0, 5),
    "speaking": ("SPEAKING", 4.0, 16),
}


def blend(colour, amount):
    """Mix a colour with the background; amount 1 is the full colour."""
    mixed = (
        int(int(BG[i:i + 2], 16) * (1 - amount) + int(colour[i:i + 2], 16) * amount)
        for i in (1, 3, 5)
    )
    return "#" + "".join(f"{value:02x}" for value in mixed)


class Window:

    def __init__(self, root, worker=None):
        self.root = root
        self.worker = worker or Worker()
        self.state = "starting"
        self.mode = "jarvis"
        self.tick = 0.0

        root.title("JARVIS")
        root.geometry("900x620")
        root.minsize(760, 520)
        root.configure(bg=BG)

        self._build_core_panel()
        self._build_chat_panel()

        self.animate()
        self.poll()
        self.update_stats()

    # ---------------- layout ----------------

    def _build_core_panel(self):
        left = tk.Frame(self.root, bg=BG, width=330)
        left.pack(side="left", fill="y", padx=(16, 8), pady=16)
        left.pack_propagate(False)

        self.title = tk.Label(
            left, text="J A R V I S", bg=BG, fg=ACCENTS["jarvis"],
            font=("Segoe UI Semibold", 18),
        )
        self.title.pack(pady=(8, 0))

        self.core = tk.Canvas(
            left, width=300, height=300, bg=BG, highlightthickness=0
        )
        self.core.pack(pady=8)

        self.caption = tk.Label(
            left, bg=BG, fg=TEXT, font=("Segoe UI", 11)
        )
        self.caption.pack()

        self.stats = tk.Canvas(
            left, width=300, height=100, bg=BG, highlightthickness=0
        )
        self.stats.pack(side="bottom")

    def _build_chat_panel(self):
        right = tk.Frame(self.root, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(8, 16), pady=16)

        controls = tk.Frame(right, bg=BG)
        controls.pack(side="bottom", fill="x", pady=(8, 0))

        self.wake_var = tk.BooleanVar(value=False)
        self.voice_var = tk.BooleanVar(value=True)

        for text, variable, command in (
            ("Wake word", self.wake_var, self.toggle_wake),
            ("Speak replies", self.voice_var, self.toggle_voice),
        ):
            tk.Checkbutton(
                controls, text=text, variable=variable, command=command,
                bg=BG, fg=TEXT, selectcolor=PANEL, activebackground=BG,
                activeforeground=TEXT, font=("Segoe UI", 10),
            ).pack(side="left", padx=(0, 12))

        row = tk.Frame(right, bg=BG)
        row.pack(side="bottom", fill="x", pady=(8, 0))

        for text, command in (("Talk", self.talk), ("Send", self.send)):
            tk.Button(
                row, text=text, command=command, bg=PANEL, fg=TEXT,
                activebackground="#1b2942", activeforeground=TEXT,
                relief="flat", padx=16, font=("Segoe UI Semibold", 10),
            ).pack(side="right", fill="y", padx=(8, 0))

        self.entry = tk.Entry(
            row, bg=PANEL, fg=TEXT, insertbackground=TEXT, relief="flat",
            font=("Segoe UI", 12),
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=8)
        self.entry.bind("<Return>", self.send)
        self.entry.focus_set()

        self.log = tk.Text(
            right, bg=PANEL, fg=TEXT, relief="flat", wrap="word", padx=14,
            pady=12, font=("Segoe UI", 11), state="disabled",
        )
        scroll = tk.Scrollbar(right, command=self.log.yview)
        self.log.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.log.pack(side="left", fill="both", expand=True)

        self.log.tag_configure("user", foreground=MUTED, spacing1=10)
        self.log.tag_configure("notice", foreground="#ffcc66", spacing1=10)
        for name, colour in ACCENTS.items():
            self.log.tag_configure(name, foreground=colour, spacing1=4)

    # ---------------- actions ----------------

    def send(self, event=None):
        text = self.entry.get().strip()

        if text:
            self.entry.delete(0, "end")
            self.worker.submit(text)

    def talk(self):
        if self.state in ("idle", "waiting"):
            self.worker.push_to_talk()

    def toggle_wake(self):
        self.worker.wake_enabled = self.wake_var.get()

    def toggle_voice(self):
        self.worker.voice_enabled = self.voice_var.get()

    def write(self, text, tag):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n", tag)
        self.log.configure(state="disabled")
        self.log.see("end")

    def on_event(self, kind, value, mode):
        self.mode = mode

        if kind == "state":
            self.state = value
        elif kind == "user":
            self.write(f"You: {value}", "user")
        elif kind == "reply":
            self.write(f"{mode.upper()}: {value}", mode)
        elif kind == "notice":
            self.write(value, "notice")
        elif kind == "mic_failed":
            self.wake_var.set(False)
            self.write(value, "notice")
        elif kind == "quit":
            self.root.after(1500, self.root.destroy)

    # ---------------- timers ----------------

    def poll(self):
        try:
            while True:
                self.on_event(*self.worker.events.get_nowait())
        except queue.Empty:
            pass

        self.root.after(50, self.poll)

    def animate(self):
        caption, speed, pulse = STATES[self.state]
        colour = ACCENTS[self.mode]
        self.tick += speed

        canvas = self.core
        canvas.delete("all")
        cx = cy = 150
        beat = math.sin(self.tick / 6) * pulse

        def circle(radius, **options):
            canvas.create_oval(
                cx - radius, cy - radius, cx + radius, cy + radius, **options
            )

        # glow and core
        for step in range(8, 0, -1):
            circle(
                30 + step * 5 + beat, outline="",
                fill=blend(colour, 0.04 * (9 - step)),
            )
        circle(30 + beat / 2, outline="", fill=colour)
        circle(14 + beat / 4, outline="", fill=blend("#ffffff", 0.85))

        # rotating arcs
        for radius, width, pieces, extent, direction in (
            (92, 4, 3, 70, 1), (112, 2, 5, 40, -1), (130, 6, 2, 50, 0.5),
        ):
            for piece in range(pieces):
                canvas.create_arc(
                    cx - radius, cy - radius, cx + radius, cy + radius,
                    start=self.tick * direction * 2 + piece * 360 / pieces,
                    extent=extent, style="arc", width=width,
                    outline=blend(colour, 0.8),
                )

        # tick marks that ripple with the state
        for index in range(60):
            angle = math.radians(index * 6)
            wave = max(0, math.sin(index / 3 + self.tick / 4)) * pulse / 2
            inner, outer = 139, 143 + wave
            canvas.create_line(
                cx + inner * math.cos(angle), cy + inner * math.sin(angle),
                cx + outer * math.cos(angle), cy + outer * math.sin(angle),
                fill=blend(colour, 0.55),
            )

        self.caption.configure(text=caption)
        self.title.configure(
            fg=colour, text=" ".join(self.mode.upper())
        )
        self.root.after(33, self.animate)

    def update_stats(self):
        colour = ACCENTS[self.mode]
        self.stats.delete("all")
        readings = [
            ("CPU", psutil.cpu_percent(interval=None)),
            ("RAM", psutil.virtual_memory().percent),
        ]
        battery = psutil.sensors_battery()

        if battery:
            readings.append(("BATTERY", battery.percent))

        for row, (name, value) in enumerate(readings):
            y = 16 + row * 30
            self.stats.create_text(
                8, y, text=name, anchor="w", fill=MUTED, font=("Segoe UI", 9)
            )
            self.stats.create_rectangle(80, y - 4, 240, y + 4, fill=PANEL, width=0)
            self.stats.create_rectangle(
                80, y - 4, 80 + 1.6 * value, y + 4, fill=colour, width=0
            )
            self.stats.create_text(
                292, y, text=f"{value:.0f}%", anchor="e", fill=TEXT,
                font=("Segoe UI", 9),
            )

        self.root.after(1500, self.update_stats)


def main():
    root = tk.Tk()
    window = Window(root)
    window.worker.start()
    root.mainloop()
