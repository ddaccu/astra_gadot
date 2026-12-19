# Astra + Godot 4.8 + Blender 5.0 — Stylized 3D Game Starter Kit

A battle-tested **architecture, skills, prompting playbook, and verification toolkit** for building large, stylized 3D games (Studio Ghibli / *Europa* / *Natsumon* aesthetic) with **GPT-6.3 Astra / OpenAI Codex**, **Godot 4.8+ (Forward+)**, and **Blender 5.0+**.

Distilled directly from building a 425-FPS, 50-sector-streaming Japanese seaside town (*Misaki Europa*) from scratch — keeping everything that actually produced studio-grade results and cutting every workflow that caused AI slop or spaghetti code.

---

## Why This Stack Wins

| Layer | Technology | Role |
|---|---|---|
| **Engine & Runtime** | **Godot 4.8+ (`Forward Plus`)** | Native C++ physics/Vulkan rendering (400+ FPS on desktop), clean text `.tscn`/`.tres` files diffs, native `.glb` import with `-colonly` auto-colliders, zero bloat. |
| **Game Logic** | **GDScript (`.gd`)** | Python-like readability, strict typing, fast iteration, zero build step. |
| **Shaders & Look-Dev** | **Godot Shading Language (`.gdshader` / GLSL)** | Custom toon lighting, 3D Sobel ink contours, depth-driven anime water, raymarched 3D voxel SDF clouds, alpha-cutout foliage. |
| **3D Assets & Animation** | **Blender 5.0+ Python (`bpy`) → `.glb`** | Parametric, reproducible meshes, smooth subdivision sculpts, armatures + baked glTF animations, automatic `-colonly` collision meshes. |
| **Textures & Volumes** | **Python (`NumPy`, `Pillow`, `OpenCV`)** | Seamless toroidal painterly texture atlases (`gouache.png`, `relief.png`), 3D SDF cloud volumes (`billow_field.png`), botanical leaf stamps, face atlases. |
| **World Data & Scale** | **Data-Driven JSON + `SectorManager`** | Reciprocal sector sockets, spatial radius streaming (scales cleanly to 50+ sectors), zero hardcoded `if sector == ...` branches. |
| **Verification** | **Headless Godot + Automated GPU Proof Rig** | Automated seam validation (`verify_seams.py`), headless gameplay/physics tests, and fixed-camera GPU PNG proofs visually audited after every pass. |

---

## Repository Layout

```text
astra-godot-3d-starter/
├── README.md                                  # Overview & quickstart
├── AGENTS.md.template                         # Lean (<45 lines) project index for Codex / Astra
├── PROMPTING_PLAYBOOK.md                      # How to prompt Astra/Codex without getting AI slop
├── LESSONS_LEARNED.md                         # Real pitfalls hit in production & exact permanent fixes
├── .agents/skills/
│   ├── blender-assembly/SKILL.md              # Anti-gap Blender geometry & overlap rules
│   ├── stylized-3d-lookdev/SKILL.md           # Locked shader, water, cloud, foliage & character laws
│   ├── godot-streaming-world/SKILL.md         # 50-sector socket-based streaming architecture
│   └── gdmcp/SKILL.md                         # Progressive-discovery Godot MCP CLI guide
└── templates/
    ├── prompts/
    │   ├── 01_lookdev_vertical_slice.md       # Phase 1: Lock visual style & traversal first
    │   ├── 02_sector_expansion.md             # Phase 2+: Add 1 new sector per fresh chat
    │   ├── 03_stylized_characters.md          # Dedicated character craft & rigging pass
    │   ├── 04_living_world_systems.md         # Unified [E] interactions, dialogues, routines & audio
    │   └── 05_surgical_fix_pass.md            # Targeted visual/gameplay bugfix pass
    └── tools/
        ├── verify_seams.py.template           # Mathematical socket & boundary validator
        ├── capture_proofs.ps1.template        # Automated PC Forward+ GPU proof runner
        └── PLAY_GAME.bat.template             # 1-click standalone Windows game launcher
```

---

## Quickstart for a New 3D Game Project

1. **Install Toolchain:**
   - **Godot 4.8+ (`Forward Plus`)** — add `godot` console & GUI binaries to `PATH`.
   - **Blender 5.0+** — accessible from CLI (`blender --background --python ...`).
   - **Python 3.11+** with `numpy`, `pillow`, `opencv-python`.
   - *(Optional)* **Godot-MCP-Native (`gdmcp`)** for live editor inspection.
2. **Bootstrap Your Repo:**
   - Copy `.agents/skills/` into your new Godot project root.
   - Copy `AGENTS.md.template` → `AGENTS.md` and fill in your game's theme, art references, and local paths.
   - Copy `templates/tools/*` into `tools/` (and `PLAY_GAME.bat` into your project root).
   - Drop 2–3 high-craft key art reference images into `docs/refs/`.
3. **Follow the Phase Loop (1 Focused Goal = 1 Fresh Codex Chat):**
   - **Phase 1 (`01_lookdev_vertical_slice.md`):** Build ONE tiny hero area and iterate until lighting, shaders, clouds, water, foliage, and camera feel genuinely film-grade. **Tag `phase-1-gold`!**
   - **Phase 2 (`02_sector_expansion.md`):** Add `SectorManager` streaming + expand 1 distinct sector per fresh chat, validating seams & GPU proofs every time.
   - **Phase 3 (`03_stylized_characters.md` → `04_living_world_systems.md`):** Give Characters their own dedicated pass first, then wire Living World interactions, dialogues, and **real CC0 `.ogg` audio** (never synthetic sine-wave nature!).
   - **Commit & git-tag every visually approved milestone** (`phase-1-gold`, `phase-2-gold`, etc.) so you never lose a clean state.

---

## Краткая памятка (RU)

- **1 сфокусированная задача = 1 свежий чат Codex.** Не сваливай в один промпт геометрию, персонажей, звук и UI — модель начнёт халтурить.
- **Сначала ПК (`Forward Plus`), без искусственных мобильных/iPad-лимитов.** Ранние лимиты полигонов заставляют ИИ резать качество травы, теней, воды и цилиндров.
- **Никогда не принимай визуал «на слово»** — проверяй живые GPU-скрины (`captures/proof_*.png`) и периодически делай покадровый обход глазами игрока.
- **Никакого процедурного `sin()`-синтеза звуков природы** — для моря, цикад, шагов и животных используй настоящие CC0 `.ogg` записи и сразу делай ползунок громкости в UI.
