# Magical island art

Rendered by `tools/render_islands.py` (Blender as a Python module, no GPU needed):

```bash
pip install bpy numpy pillow
python tools/render_islands.py              # all islands, about 45 minutes on 4 cores
python tools/render_islands.py dino-valley  # just one
```

| File | What it is |
|---|---|
| `<slug>-sky.webp` | The sky, 1200x900, drawn behind the island |
| `<slug>-0.webp` | The bare island on a transparent background |
| `<slug>-1.webp` to `-6.webp` | The same island with 1 to 6 builds |
| `<slug>-thumb.webp` | Small finished picture for the picker and student cards |

Scenes are described in `tools/islands/scenes.py`; names and build lists are in
`src/islands.js`. Everything is made by the script: CC0, free to use.
