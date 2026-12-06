# Test Prototypes (`drafts/test_prototypes/`)

Reproducible procedural scripts for the independent visual prototypes saved to `animation/test/`:

- `generate_sword_run.py` -> `animation/test/sword_run_new/` (12 frames @ 16 FPS, 400×400 RGBA)
- `generate_fireball_straight.py` -> `animation/test/vfx_fireball_straight/` (10 frames loop @ 18 FPS, 256×128 RGBA)
- `generate_explosion_burst.py` -> `animation/test/vfx_explosion_burst/` (14 frames one-shot @ 18 FPS, 320×256 RGBA)

Run all three generators from repo root:

```powershell
.\.venv\Scripts\python.exe drafts\test_prototypes\generate_sword_run.py
.\.venv\Scripts\python.exe drafts\test_prototypes\generate_fireball_straight.py
.\.venv\Scripts\python.exe drafts\test_prototypes\generate_explosion_burst.py
```

Generated PNG/GIF files remain ignored by git; interactive HTML/JS previews and `provenance.json` are tracked.
