<p align="center">
  <img src="assets/pip.gif" alt="Pip the hamster" width="192">
</p>

<h1 align="center">Pip the Hamster</h1>

<p align="center">
  A tiny desktop pet for Windows: a golden hamster in a teal quest cape who wanders along your taskbar,
  waves at you, and checks every corner before the party moves on.
</p>

<p align="center">
  <img src="assets/poses.png" alt="Pip waving, leaping, focusing and inspecting" width="600">
</p>

## Download

**Easiest:** grab `Pip.exe` from the [Releases](../../releases) page and double-click it.
No Python needed, no install, works offline.

## What Pip does

- Wanders back and forth along the top of your taskbar
- Waves, jumps, thinks, waits patiently and occasionally sulks on his own
- Turns his head to follow your mouse cursor when it's close (16 directions)
- Always stays on top of your other windows

| Action | What happens |
| --- | --- |
| Click | Pip waves (or jumps) |
| Double-click | Jump |
| Drag | Pick him up, let go and he drops back down |
| Right-click | Menu: wave, jump, think, walk, sit still, size, quit |

To close Pip, right-click him and choose **Goodbye, Pip**.

## Run from source

Requires Python 3.9+ on Windows.

```bash
git clone https://github.com/tbeaird1/pip-desktop-pet.git
cd pip-desktop-pet
pip install -r requirements.txt
pythonw pip_pet.pyw
```

Or just double-click **Start Pip.bat**.

### Build your own Pip.exe

Double-click **Make Pip.exe.bat**. The finished file appears in `dist\Pip.exe`.

## Customize

Everything tweakable lives in `pet.json`:

- `scale`: default size (0.6 = 60% of the original 192×208 frames)
- `frameMs`: how fast each animation plays, in milliseconds per frame
- `animations`: which spritesheet row each animation uses

Want your own pet? Swap in any spritesheet with the same layout: 8 columns × 11 rows of 192×208 cells
(rows 0–8 are animations, rows 9–10 are 16 look directions, 22.5° apart, starting at "up" and going clockwise).
This is the same layout Codex pets use, so a Codex pet's spritesheet should drop right in.

## How it works

Plain Python with `tkinter` and Pillow, in one file (`pip_pet.pyw`):

- A borderless, always-on-top window with a "magic" transparent colour, so only Pip shows
- Each frame is cut from the spritesheet, and its soft edges are blended into his outline so they look clean
- Two loops: one flips animation frames, one handles walking, jumping and gravity at ~60 fps
- A small random "brain" picks what Pip does next

> **Note:** see-through windows use a Windows-only feature. On macOS/Linux Pip runs, but with a coloured box around him.

## Credits

- Code: [tbeaird1](https://github.com/tbeaird1)
- Pip's artwork was created with the pet creator in OpenAI Codex.

## License

[MIT](LICENSE)
