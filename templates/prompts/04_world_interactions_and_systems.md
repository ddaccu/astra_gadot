# World Systems Pass — Unified `[E]` Interactions, Dialogue, AI Routines, Real Audio & Minimal HUD

Read `AGENTS.md`, `.agents/skills/godot-streaming-world/SKILL.md`, and `.agents/skills/godot-3d-engineering/SKILL.md` first.

**Locked Wins (DO NOT REGRESS):** Do NOT modify existing level geometry, shaders, textures, or character models.

## 1. Unified Data-Driven `[E]` Interaction Registry (`scripts/world/interactable.gd`)
- Build one reusable `Interactable` base in group `"interactables"` (`priority`, `can_interact(player)`, `prompt_text()`, `interact(player)`, line-of-sight raycast), owned by each `StreamedSector` so unloading cleanly frees every interaction with zero leaks.
- Clear priority hierarchy: `Door > Actor > Station/Seat/Container/Rest > Vehicle`.

## 2. Dialogue UI, Data-Driven Scripts & NPC Routines
- Store all dialogue in JSON (`world/dialogue/*.json`), parameterized by game state / time of day, with clean metadata hooks for future quests, inventory, or custom mechanics.
- Build a responsive bottom-center dialogue card (`dialogue_box.gd`) with speaker nameplate, typewriter reveal, `[E]`/`Space`/`Click` advance, and `Esc` cancel; active NPC pauses patrol, turns smoothly toward the player, and gestures.
- Support optional `"waypoints"` / `"routine"` arrays in sector JSON so NPCs walk smoothly between safe flat points using their baked `Walk` stride (zero sliding, zero wall clipping).

## 3. Core Everyday World Interactables
- **Sitting (`seat_interactable.gd`):** Auto-attach to seats; smooth approach to dry front position, baked `Sit` animation with free camera orbit, clean stand-up on `E`/`Space`/`WASD` onto verified dry ground.
- **Interactive Stations / Shops / Terminals:** Clean compact picker UI (`↑/↓`, `1..4`, mouse click, `Esc`), visual/audio feedback, toast confirmation.
- **Rest / Time-Skip / Save Points:** Smooth fade transition updating world clock/state cleanly.

## 4. Clean Audio Architecture & Live Volume Slider (CRITICAL RULE!)
- **NEVER synthesize organic ambient beds (water, wind, insects, animals, footsteps, crowds) with raw `sin()` waves in code** — synthetic sine ambience causes piercing whistling and droning!
- Load real `.ogg`/`.wav` recordings from `assets/audio/` with graceful silent fallback when a file is absent; keep procedural `AudioStreamWAV` strictly for short tonal chimes/bells/UI clicks.
- Add a **Master Volume Slider (`0–100%`)** directly inside the `[F1]` Controls/Settings panel (automatically unlocking mouse cursor while open and restoring capture on close!) + `M` mute toggle.

## 5. Minimal HUD (`scripts/ui/game_hud.gd`)
- Keep the screen unobstructed (compact corner clock/status pill + `[F1]` Controls/Volume toggle; auto-hide during `--capture-proofs` except dedicated UI proof plates).

## Verification
1. Add headless `scripts/tools/world_systems_test.gd` wired into `tools/verify_project.ps1` testing patrols, dialogue states, sitting/standing on every seat, station pickers, volume slider & `M` mute, and leak-free sector unload while a modal interaction is active!
2. Capture and visually inspect dedicated UI/interaction GPU proof PNGs (dialogue card, sitting alignment, picker UI, controls + volume slider).
