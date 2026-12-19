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
| **Textures & Build Tools** | **Python (`NumPy`, `Pillow`, `OpenCV`)** | Automated periodic/seamless texture generation, normal-map derivation, and mathematical seam validation. |
| **World Scaling** | **Data-Driven JSON + `SectorManager`** | Reciprocal sector sockets + spatial radius streaming (scales cleanly to 50+ sectors with zero per-sector code branching). |
| **QA & Verification** | **Headless Godot + Automated GPU Proof Rig** | Automated seam validation (`verify_seams.py`), headless physics/gameplay regression tests, and fixed-camera GPU PNG verification after every pass. |

---

## Repository Layout

```text
astra-godot-3d-starter/
├── README.md                                     # Stack overview & quickstart
├── AGENTS.md.template                            # Lean (<45 lines) project index for Codex / Astra
├── PROMPTING_PLAYBOOK.md                         # Universal Astra / Codex prompting & QA workflow
├── LESSONS_LEARNED.md                            # Hard-won 3D engineering pitfalls & permanent fixes
├── .agents/skills/
│   ├── blender-assembly/SKILL.md                 # Zero-gap Blender geometry, bmesh, seams & -colonly laws
│   ├── godot-3d-engineering/SKILL.md             # Shadows, textures, 120/165Hz camera, vehicles, rigs & audio
│   ├── godot-streaming-world/SKILL.md            # 50+ sector socket streaming, SectorManager & interactables
│   └── gdmcp/SKILL.md                            # Progressive-discovery Godot MCP CLI guide
└── templates/
    ├── prompts/
    │   ├── 01_vertical_slice_and_pipeline.md     # Phase 1: Establish pipeline, rendering & traversal baseline
    │   ├── 02_sector_expansion.md                # Phase 2+: Add 1 new sector per fresh chat
    │   ├── 03_characters_and_rigging.md          # Dedicated character mesh, skeleton & camera pass
    │   ├── 04_world_interactions_and_systems.md  # Unified interactables, dialogue, AI routines & audio
    │   └── 05_surgical_fix_pass.md               # Root-cause targeted bugfix pass
    └── tools/
        ├── verify_seams.py.template              # Mathematical sector bounds, socket & doorway validator
        ├── capture_proofs.ps1.template           # Automated PC Forward+ GPU screenshot runner
        └── PLAY_GAME.bat.template                # 1-click standalone Windows game launcher
```

---

## Quickstart for Any New 3D Game

1. **Install Toolchain:**
   - **Godot 4.8+ (`Forward Plus`)** on `PATH`
   - **Blender 5.0+** CLI (`blender --background --python ...`)
   - **Python 3.11+** (`numpy`, `pillow`, `opencv-python`)
   - *(Optional)* **Godot-MCP-Native (`gdmcp`)** for live editor inspection
2. **Bootstrap Project:**
   - Copy `.agents/skills/` into your new Godot project root.
   - Copy `AGENTS.md.template` → `AGENTS.md` and define your own art direction, genre, and paths.
   - Copy `templates/tools/*` into `tools/` (and `PLAY_GAME.bat` to root).
   - Add your own art/visual reference images under `docs/refs/`.
3. **Build in Clean, Isolated Passes (1 Goal = 1 Fresh Chat):**
   - **Phase 1:** Build one compact vertical slice to lock your rendering baseline, asset pipeline, and smooth 120/165Hz movement. Commit & tag `phase-1-gold`.
   - **Phase 2:** Establish `SectorManager` streaming and expand 1 sector per fresh chat, validating reciprocal sockets and GPU proofs every time.
   - **Phase 3+:** Keep Character Rigging, World Systems/UI, and Audio in clean dedicated passes. Commit & tag every visually verified milestone.

---

## Краткая памятка (RU)

- **1 сфокусированная задача = 1 свежий чат Codex.** Не смешивай в одном промпте новую локацию, персонажей, UI и звук.
- **Сначала ПК (`Forward Plus`), без преждевременных мобильных лимитов.** Искусственные лимиты полигонов/draw calls на старте заставляют модель резать качество геометрии, теней и текстур.
- **Все сектора — строго через JSON, сокеты и `SectorManager`** (никаких `if sector == "..."` в коде) — тогда любую локацию можно точечно править в любой момент, не ломая остальные 49.
- **Никакого `sin()`-синтеза органики в аудио** — для фоновых звуков используй реальные `.ogg`/`.wav` записи и сразу выводи ползунок громкости в UI.
