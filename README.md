# Astra + Godot 4.8 + Blender 5.0 — Universal 3D Game Starter Kit

A **100% style-agnostic, genre-agnostic** engineering architecture, skill pack, prompting playbook, and verification toolkit for building scalable 3D games with **GPT-6.3 Astra / OpenAI Codex**, **Godot 4.8+ (`Forward Plus`)**, and **Blender 5.0+**.

Whether you are building a sci-fi station, medieval RPG, cyberpunk city, survival island, or cozy exploration game, this repo captures the **universal engineering laws** that prevent geometry gaps, Z-fighting, camera jitter, lighting artifacts, audio bugs, and spaghetti architecture as a project scales to **50+ modular sectors**.

---

## Core Tech Stack

| Layer | Technology | Why It Works |
|---|---|---|
| **Engine & Runtime** | **Godot 4.8+ (`Forward Plus`)** | Native C++ physics & Vulkan rendering, clean text-diffable `.tscn`/`.tres` files, native `.glb` import with automatic `-colonly` colliders, fast headless CLI testing. |
| **Gameplay & Systems** | **GDScript (`.gd`)** | Clean, readable, strictly-typed scripting with zero compile latency while heavy systems run in C++. |
| **3D Assets & Rigging** | **Blender 5.0+ Python (`bpy` / `bmesh`) → `.glb`** | Parametric, reproducible geometry with mathematical overlap checks, smooth armatures, baked glTF animations, and matching `-colonly` collision shapes. |
| **Textures & Build Tools** | **Python (`NumPy`, `Pillow`, `OpenCV`)** | Periodic texture generation, normal-map derivation, and the audits that read exported models. |
| **World Scaling** | **Data-Driven JSON + `SectorManager`** | Reciprocal sector sockets + spatial radius streaming (scales cleanly to 50+ sectors with zero per-sector code branching). |
| **QA & Verification** | **Gates on the finished files + closeups** | Corner, placement, library and seam audits with self-tests, headless gameplay tests, a pre-commit hook, and eye-level GPU captures after every pass. |

---

## Repository Layout

```text
astra-godot-3d-starter/
├── README.md
├── AGENTS.md.template          # Agent index: work loop, and every law next to its check
├── PROMPTING_PLAYBOOK.md       # How to direct Astra / Codex
├── LESSONS_LEARNED.md          # Real defects and their permanent fixes
├── .agents/skills/
│   ├── blender-assembly/       # Corners, joints, shape recipe, library props
│   ├── godot-3d-engineering/   # Shadows, textures, camera, vehicles, rigs, audio
│   ├── godot-streaming-world/  # Sectors, sockets, interactables
│   └── gdmcp/                  # Live editor inspection
├── templates/prompts/          # Fill in and send, one per chat
│   ├── 01_vertical_slice_and_pipeline.md
│   ├── 02_new_sector.md        # Four stages, four chats
│   ├── 03_characters_and_rigging.md
│   ├── 04_new_mechanic.md
│   ├── 05_repair.md
│   ├── 06_new_prop.md
│   └── 07_new_room.md
└── kit/                        # A small Godot project that already passes every gate
    ├── assets/blender/         # mesh_kit.py, masonry.py, props/, build.py
    ├── world/                  # master plan, sector rows, prop passports
    ├── scripts/                # prop loader, closeup camera, portrait sheet, example test
    ├── tools/                  # the gates below
    └── .githooks/pre-commit    # fast gates on every commit
```

## The Gates

| Tool | What it refuses |
|---|---|
| `tools/audit_joints.py` | Wall corners with a bite, a stub, a ledge or a slit. Reads the exported `.glb` files. |
| `tools/audit_props.py` | Props that float, sink, cross something or are buried in it. |
| `tools/verify_library.py` | Props without a passport, with stale sizes or outside their triangle budget. |
| `tools/verify_seams.py` | Sector sockets that do not match, overlapping sectors, narrow doors. |
| `tools/verify_project.ps1` | All of the above, their self-tests, Godot import, boot and headless tests. |

For the eyes: `tools/closeups.ps1` (any viewpoint), `tools/prop_sheet.ps1` (prop portraits), `tools/capture_proofs.ps1` (standing plates).

---

## Quickstart

1. **Install** Godot 4.8+, Blender 5.0+, Python 3.11+ with `numpy`. Put `godot` and `blender` on `PATH`, or set the environment variables `GODOT` and `BLENDER`. On Windows use the `*_console.exe` of Godot for the gates.
2. **Copy** everything inside `kit/`, including `.githooks`, and `.gitignore` and `.agents/` into your project folder. For an existing game leave out `project.godot`.
3. **Copy** `AGENTS.md.template` to `AGENTS.md` and `templates/prompts/` to `docs/prompts/`. Fill in the brackets, add reference images under `docs/refs/`.
4. **Switch the hook on** and run the gate once:

```powershell
git config core.hooksPath .githooks
powershell -ExecutionPolicy Bypass -File tools/verify_project.ps1
```

5. **Build** the vertical slice with prompt 01, then one prompt per chat. Replace the `example_*` files as you go. The self-test of `audit_props.py` uses the example yard: point it at a place of your own before you delete that.

An existing game with old broken corners can list them in `tools/joint_debt.json`. The list may only get shorter.

---

## Краткая памятка (RU)

- **Одна задача = один свежий чат.** До трёх предметов, или одна комната, или одна механика, или один этап сектора.
- **Правило словами не работает, работает проверка.** Повторилась ошибка: сделай инструмент, с которым её нельзя допустить, и проверку, которая её ловит. Хук не пропустит плохой коммит.
- **Стена с поворотом строится одним путём** `masonry.run()`, никогда из двух коробок.
- **Всё, что можно взять в руки, живёт в библиотеке предметов** и ставится строкой `[id, x, y, z, yaw]` в JSON. Вторая комната стоит уже строк, а не моделей.
- **К каждому запросу на форму прикладывай фото.** Потом сравнивай портрет предмета с фото.
- **Смотри вблизи, с высоты глаз.** Красивый общий план прячет дефекты.
- **Сначала ПК (`Forward+`)**, без лимитов под другие платформы.
- **Фоновые звуки только записанные**, никакого `sin()`.
