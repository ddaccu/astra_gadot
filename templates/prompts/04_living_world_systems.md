# Living World Pass — Unified `[E]` Interactions, Dialogues, NPC Routines, Real CC0 Audio & Minimal HUD

Read `AGENTS.md`, `.agents/skills/godot-streaming-world/SKILL.md`, and `.agents/skills/stylized-3d-lookdev/SKILL.md` first.

**Locked Wins (DO NOT REGRESS):** Do NOT alter existing world geometry, shaders, water, clouds, or character models.

## 1. Unified Data-Driven `[E]` Interaction Registry (`scripts/world/interactable.gd`)
- Build one reusable `Interactable` base in group `"interactables"` (`priority`, `can_interact(player)`, `prompt_text()`, `interact(player)`), owned by each `StreamedSector` so unloading cleanly frees every interaction with zero dangling references.
- Clean priority: `Door > Resident/Animal > Shop/Vending/Seat/Rest > Vehicle`.

## 2. Stylized Dialogue Box, Resident Stories & Gentle Patrols
- Data-driven `world/dialogue/residents.json` with distinct `morning`, `day`, `dusk`, and `night` lines per resident (+ optional metadata fields for future quests/learning hooks).
- Warm stylized bottom-center dialogue card (`dialogue_box.gd`) with speaker nameplate, typewriter reveal, `[E]`/`Space`/`Click` advance, `Esc` cancel; NPC stops walking, faces player smoothly, and waves/gestures.
- Optional `"waypoints"` / `"routine"` arrays in sector JSON so NPCs stroll naturally along flat safe ground using their baked `Walk` stride (`~1.05 m/s`, zero sliding or wall clipping!).

## 3. Tactile Everyday World Interactions
- **Sitting (`seat_interactable.gd`):** Auto-attach to benches & floor cushions; Hero walks to dry approach, plays `Sit` animation facing the view (free camera orbit!), and stands cleanly on `E`/`Space`/`WASD`.
- **Vending / Shops (`vending_interactable.gd`):** Sleek compact item picker + physical/visual dispensed item + pleasant sound + toast.
- **Petting Animals:** Happy animation + floating heart/sparkle particles + toast.
- **Resting at Home (`rest_interactable.gd`):** Clean 4-choice time-of-day selector with smooth fade & chime.

## 4. Clean Audio Architecture & Live Volume Slider (CRITICAL RULE!)
- **NEVER synthesize ambient nature loops (ocean surf, cicadas, crickets, birds, tire noise) with raw `sin()` waves in GDScript** — synthetic sine-wave nature sounds produce harsh whistling and droning!
- Instead:
  - Load real CC0 `.ogg` field recordings from `assets/audio/` (with graceful silent fallback if an `.ogg` bed isn't placed yet).
  - Reserve short procedural `AudioStreamWAV` ONLY for clean musical chimes/bells/clicks (crossing bell, bike bell, wind chime, sliding wood door, soft UI blip).
  - Expose a **Master Volume Slider (`0–100%`)** directly inside the `[F1] Controls` panel (unlocking cursor nicely while `[F1]` is open) + `M` mute hotkey!

## 5. Minimal Cinema-First HUD (`scripts/ui/town_hud.gd`)
- Subtle top-left time-of-day clock pill + subtle top-right `[F1] Controls` hint (screen stays 95% unobstructed; auto-hide during `--capture-proofs` except dedicated UI proof plates).

## Verification
1. Add headless `scripts/tools/living_town_test.gd` wired into `tools/verify_project.ps1` testing patrols, all 4 time-of-day dialogues, sitting/standing on every bench, vending/rest menus, volume slider & `M` mute, and leak-free sector unload while a modal is active!
2. Capture and visually inspect 4 UI/gameplay GPU proof PNGs (dialogue box, hero sitting at sunset, animal pet hearts, vending/controls UI).
