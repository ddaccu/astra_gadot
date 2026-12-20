# GPT-6.3 Astra / Codex — Universal 3D Game Prompting Playbook

Battle-tested workflow and prompting rules for directing **GPT-6.3 Astra / OpenAI Codex** to build clean, scalable, non-slop 3D games in **Godot 4.8+ + Blender 5.0+** — applicable to any genre or visual style.

---

## 1. Core Workflow Rules

### DO:
- **1 Focused Goal = 1 Fresh Codex Chat.**
  Long multi-hour chats accumulate stale assumptions and start piling patches onto patches. Complete one clear milestone → inspect live → `git commit` + `git tag` → start a fresh chat for the next pass.
- **Keep `AGENTS.md` Lean (<70 lines).**
  Put the work loop and a table of laws in `AGENTS.md`, each law next to the tool that enforces it, and detailed domain specs in `.agents/skills/*/SKILL.md`. Models reliably follow crisp, modular docs and drift when buried in 600-line prompt walls.
- **Prove Your Pipeline on One Compact Vertical Slice First.**
  Before building 10–50 sectors, lock your Blender→Godot export pipeline, seamless texture setup, lighting/shadow stability, and 120/165Hz player controller on ONE small test district. Tag `phase-1-gold`, then scale.
- **Separate Engineering & Art Domains Into Dedicated Passes:**
  - Architecture / Sector Expansion ≠ Character Modeling & Rigging ≠ UI / Interactions / Audio.
  - Bundling multiple heavy domains into one prompt causes the model to rush craft just to check off every bullet.
- **Build PC `Forward+` First (No Premature Mobile/Web Handicaps).**
  Hard mobile polygon or draw-call gates on Day 1 force the model to silently degrade cylinder smoothness, foliage density, shadow distance, and shader fidelity. Ship PC quality first; treat mobile/console optimization as a separate LOD/port pass later.
- **Demand Quantitative Contracts + Automated Verification:**
  - Bad: *"Make clean walls, nice stairs, good doors, and working streaming."*
  - Good: *"Build walls that turn as one `masonry.run()` path; separate interior floor/trim planes `>= 0.008 m`; doorways `>= 1.30 × 2.15 m`; single sloped `-colonly` stair ramp; pass `verify_seams.py`, `verify_project.ps1`, and inspect freshly rendered GPU PNGs in `captures/`."*

- **Turn Every Repeated Mistake Into a Gate.**
  If you are about to write the same rule into a prompt for the second time, stop. Give the model a builder that cannot make the mistake, a check that reads the finished files, and a sabotage test that proves the check. The pre-commit hook in `kit/.githooks` then refuses the bad commit without you.
- **Size the Pass So It Can Be Finished Well.**
  Three props, one room, one mechanic or one sector stage. Attach a reference photo to every request for shapes.

### DO NOT:
- **Do NOT use heavy multi-agent ticket bureaucracy (10-slice ceremonies) for solo/small-team 3D dev.**
  It burns huge time on process overhead and incentivizes passing placeholder box geometry just to close tickets.
- **Do NOT patch symptoms on top of broken source generators.**
  Always root-cause defects back to the source Blender script, texture generator, shader, or JSON manifest and fix cleanly at the source.
- **Do NOT trust "looks good" without GPU screenshot inspection AND eye-level playtesting.**
  Overhead proofs miss ~30% of defects (clipping benches, poles blocking paths, underwater terrain drop-offs, Z-fighting seams, bad audio, camera clipping).

---

## 2. The 5-Part Prompt Structure (~70–120 lines, Crisp English)

1. **Context & Protected Wins (5 lines):**
   - Instruct the agent to read `AGENTS.md` and only the relevant `SKILL.md` files.
   - Explicitly list what ALREADY works and **MUST NOT regress**.
2. **Exact Scope & File Ownership (3–5 numbered sections):**
   - Name the exact target directories/files (`assets/blender/...`, `scripts/...`, `shaders/...`, `world/sectors/...`).
   - Specify measurable geometry, physics, schema, and lifecycle requirements.
3. **Explicit Anti-Patterns ("NEVER do X"):**
   - Call out the exact pitfalls to forbid (e.g., *"NEVER hardcode sector names in GDScript"*, *"NEVER place props within 1.4 m of walkway centerlines"*, *"NEVER synthesize ambient nature with raw `sin()` waves"*).
4. **Automated Verification Gates:**
   - `python tools/verify_seams.py`
   - `powershell -File tools/verify_project.ps1` (including a new headless regression test for the feature being added!)
   - `powershell -File tools/closeups.ps1 -Shots shots.json` for the new work, at eye height from 1.5 to 2 m
   - `powershell -File tools/capture_proofs.ps1` for the standing plates of the whole game
5. **Visual Self-Critique Before Closing:**
   - Require at least three visible faults in writing, then their repair, then the same shots again. "Looks good" is not an answer.

---

## 3. Human-in-the-Loop QA Cycle (Between Every Pass)

1. Launch the standalone game directly via `PLAY_GAME.bat` (avoids Godot Editor tab/re-import conflicts while iterating).
2. Walk/drive through the new area at **player eye-level** across different times of day / lighting states and screenshot any flaw.
3. Map each screenshot to its exact file + root cause BEFORE writing the next prompt.
4. Promote any recurring defect into a check in `tools/`. Use `AGENTS.md` or a skill only for what no tool can measure.
5. `git commit` + `git tag phase-X-gold` once verified clean!
