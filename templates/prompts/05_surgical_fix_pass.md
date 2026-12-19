# Surgical Fix & Root-Cause Polish Pass — <SHORT_TITLE>

Read `AGENTS.md`, `.agents/skills/blender-assembly/SKILL.md`, and `.agents/skills/godot-3d-engineering/SKILL.md` first.

**Preserve What Works (DO NOT REGRESS):**
- <List everything that passed visual & gameplay QA and MUST remain untouched.>

**Rule:** Fix root causes cleanly in the source Blender scripts, texture generators, shaders, or JSON manifests — never slap workarounds on top of broken assets or scripts.

## Mandatory Fixes (Exact Root Causes)
1. **<Issue 1 Title> (`<exact file path & function/line>`):**
   - *Observed symptom:* <exact defect seen during eye-level playtesting / screenshot>
   - *Root cause:* <exact geometry, shader, or script cause>
   - *Clean fix:* <exact measurable target behavior>
2. **<Issue 2 Title> (`<exact file path>`):**
   - *Observed symptom:* ...
   - *Root cause:* ...
   - *Clean fix:* ...
3. **<Issue 3 Title> (`<exact file path>`):**
   - ...

## Verification
1. Rebuild affected textures/models cleanly (`assets/blender/build.py`) with zero orphan files.
2. Run `python tools/verify_seams.py` — MUST PASS (`pass: true`).
3. Run `powershell -File tools/verify_project.ps1` — MUST PASS with 0 errors (add a regression assertion for each gameplay/physics fix!).
4. Run `powershell -File tools/capture_proofs.ps1` including dedicated eye-level close-up proof shots targeting every fix above, and **visually inspect every rendered PNG** before reporting done.
