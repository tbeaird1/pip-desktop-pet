"""Pip - a standalone desktop pet (no Codex needed, works offline).

Left-click   : Pip waves (or jumps)
Drag         : pick Pip up and move him
Double-click : jump
Right-click  : menu (wave, jump, sit, walk, size, quit)
Move your mouse near Pip and he looks at it.

Needs: Python 3 + Pillow  (pip install pillow)
"""
import json
import math
import random
import sys
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk

HERE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
CONFIG = json.loads((HERE / "pet.json").read_text(encoding="utf-8"))
KEY = "#ff00fe"  # window colour that Windows makes see-through


# ---------------------------------------------------------------- sprites
def load_frames(scale):
    sheet = Image.open(HERE / CONFIG["spritesheet"]).convert("RGBA")
    cw, ch = CONFIG["cellWidth"], CONFIG["cellHeight"]
    w, h = round(cw * scale), round(ch * scale)
    outline = Image.new("RGBA", (w, h), (60, 30, 20, 255))
    key = Image.new("RGBA", (w, h), KEY)

    def cell(r, c):
        im = sheet.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
        if not im.getchannel("A").getbbox():
            return None
        im = im.resize((w, h), Image.Resampling.LANCZOS)
        # Soft edges can't be half see-through in a tk window, so blend them
        # into Pip's dark outline colour, then cut everything else out.
        a = im.getchannel("A")
        solid = Image.alpha_composite(outline, im)
        mask = a.point(lambda v: 255 if v > 40 else 0)
        out = key.copy()
        out.paste(solid, (0, 0), mask)
        return ImageTk.PhotoImage(out.convert("RGB"))

    anims = {}
    for name, row in CONFIG["animations"].items():
        frames = [cell(row, c) for c in range(8)]
        anims[name] = [f for f in frames if f is not None]
    look = [cell(9 + i // 8, i % 8) for i in range(16)]
    return anims, look, w, h


# ---------------------------------------------------------------- the pet
class Pip:
    def __init__(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.config(bg=KEY)
        try:
            self.root.attributes("-transparentcolor", KEY)  # Windows
        except tk.TclError:
            pass
        self.scale = CONFIG.get("scale", 0.6)
        self.label = tk.Label(self.root, bg=KEY, bd=0)
        self.label.pack()
        self.build()

        sw = self.root.winfo_screenwidth()
        self.floor = self.work_area_bottom() - self.h
        self.x = float(random.randint(100, max(101, sw - self.w - 100)))
        self.y = float(self.floor)
        self.vy = 0.0
        self.state, self.frame, self.loops = "idle", 0, 3
        self.target_x = None
        self.dragging = False
        self.press = None

        self.label.bind("<ButtonPress-1>", self.on_press)
        self.label.bind("<B1-Motion>", self.on_drag)
        self.label.bind("<ButtonRelease-1>", self.on_release)
        self.label.bind("<Double-Button-1>", lambda e: self.play("jumping"))
        self.label.bind("<Button-3>", self.menu)

        self.animate()
        self.physics()

    # -- setup
    def build(self):
        self.anims, self.look, self.w, self.h = load_frames(self.scale)

    def work_area_bottom(self):
        """Bottom of the screen above the Windows taskbar."""
        try:
            import ctypes
            from ctypes import wintypes
            rect = wintypes.RECT()
            ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(rect), 0)
            return rect.bottom
        except Exception:
            return self.root.winfo_screenheight() - 48

    # -- actions
    def play(self, state, loops=1):
        if state == "jumping" and self.y >= self.floor - 1:
            self.vy = -9 * self.scale / 0.6
        self.state, self.frame, self.loops = state, 0, loops
        self.target_x = None

    def walk_to(self, x):
        self.target_x = max(0, min(self.root.winfo_screenwidth() - self.w, x))
        self.state = "running-right" if self.target_x > self.x else "running-left"
        self.frame, self.loops = 0, 999

    def choose_next(self):
        r = random.random()
        sw = self.root.winfo_screenwidth()
        if r < 0.40:
            self.walk_to(self.x + random.choice([-1, 1]) * random.randint(120, 500))
        elif r < 0.55:
            self.play("review", 2)
        elif r < 0.65:
            self.play("waiting", 2)
        elif r < 0.72:
            self.play("waving", 2)
        elif r < 0.78:
            self.play("jumping")
        elif r < 0.82:
            self.play("running", 2)
        elif r < 0.85:
            self.play("failed")
        else:
            self.play("idle", random.randint(2, 5))
        if self.target_x is not None and not (0 <= self.target_x <= sw):
            self.play("idle", 2)

    # -- mouse
    def on_press(self, e):
        self.press = (e.x_root, e.y_root, self.x, self.y)
        self.dragging = False

    def on_drag(self, e):
        if not self.press:
            return
        px, py, ox, oy = self.press
        if abs(e.x_root - px) + abs(e.y_root - py) > 5:
            self.dragging = True
            self.state, self.target_x, self.vy = "jumping", None, 0
            self.frame = 2  # dangling pose
            self.x, self.y = ox + e.x_root - px, oy + e.y_root - py
            self.place()

    def on_release(self, e):
        was_drag, self.dragging, self.press = self.dragging, False, None
        if was_drag:
            self.play("idle", 2)  # falls back to the floor via physics
        else:
            self.play(random.choice(["waving", "waving", "jumping"]), 2)

    def menu(self, e):
        m = tk.Menu(self.root, tearoff=0)
        m.add_command(label="Wave", command=lambda: self.play("waving", 3))
        m.add_command(label="Jump", command=lambda: self.play("jumping"))
        m.add_command(label="Think", command=lambda: self.play("review", 3))
        m.add_command(label="Walk somewhere",
                      command=lambda: self.walk_to(random.randint(0, self.root.winfo_screenwidth())))
        m.add_command(label="Sit still", command=lambda: self.play("idle", 20))
        size = tk.Menu(m, tearoff=0)
        for label, s in [("Small", 0.4), ("Medium", 0.6), ("Large", 0.85), ("Huge", 1.0)]:
            size.add_command(label=label, command=lambda new_scale=s: self.resize(new_scale))
        m.add_cascade(label="Size", menu=size)
        m.add_separator()
        m.add_command(label="Goodbye, Pip", command=self.root.destroy)
        m.tk_popup(e.x_root, e.y_root)

    def resize(self, s):
        self.scale = s
        self.build()
        self.floor = self.work_area_bottom() - self.h
        self.y = min(self.y, self.floor)

    # -- loops
    def place(self):
        self.root.geometry(f"{self.w}x{self.h}+{int(self.x)}+{int(self.y)}")

    def mouse_look(self):
        """Return a look frame if the mouse is close, else None."""
        if self.state != "idle" or self.dragging:
            return None
        mx, my = self.root.winfo_pointerxy()
        cx, cy = self.x + self.w / 2, self.y + self.h * 0.35
        dx, dy = mx - cx, my - cy
        dist = math.hypot(dx, dy)
        if dist < self.w * 0.45 or dist > 350:
            return None
        deg = (math.degrees(math.atan2(dx, -dy)) + 360) % 360  # 0 = up, clockwise
        return self.look[round(deg / 22.5) % 16]

    def animate(self):
        frames = self.anims[self.state]
        if self.dragging:
            img = frames[min(2, len(frames) - 1)]
        else:
            img = self.mouse_look() or frames[self.frame % len(frames)]
            self.frame += 1
            if self.frame >= len(frames):
                self.frame = 0
                self.loops -= 1
                if self.loops <= 0 and self.target_x is None:
                    self.choose_next()
        self.label.config(image=img)
        self.root.after(CONFIG["frameMs"].get(self.state, 150), self.animate)

    def physics(self):
        if not self.dragging:
            if self.target_x is not None:
                speed = 4 * self.scale / 0.6
                if abs(self.target_x - self.x) <= speed:
                    self.x, self.target_x = self.target_x, None
                    self.play("idle", random.randint(2, 4))
                else:
                    self.x += speed if self.target_x > self.x else -speed
            if self.y < self.floor or self.vy < 0:
                self.vy += 0.7
                self.y = min(self.floor, self.y + self.vy)
                if self.y >= self.floor:
                    self.vy = 0
            self.place()
        self.root.after(16, self.physics)

    def run(self):
        self.place()
        self.root.mainloop()


if __name__ == "__main__":
    Pip().run()
