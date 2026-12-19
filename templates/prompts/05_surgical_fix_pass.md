# Surgical Fix & Polish Pass — <SHORT_TITLE>

Read `AGENTS.md` and `.agents/skills/stylized-3d-lookdev/SKILL.md` first.

**Preserve What Works (DO NOT REGRESS):**
- <List everything that passed visual/gameplay QA and MUST stay untouched.>

**Rule:** Fix root causes cleanly in the source Blender generators, shaders, or JSON data — do NOT slap hacky patches on top of broken meshes or scripts.

## Mandatory Fixes (Exact Root Causes)
1. **<Issue 1 Title> (`<exact file path & line/function>`):**
   - *Observed symptom:* <exact bug seen in eye-level playtesting / screenshot>
   - *Root cause:* <exact code/geometry reason>
   - *Clean fix:* <exact measurable target state>
2. **<Issue 2 Title> (`<exact file path>`):**
   - *Observed symptom:* ...
   - *Root cause:* ...
   - *Clean fix:* ...
3. **<Issue 3 Title> (`<exact file path>`):**
   - ...

## Verification
1. Rebuild affected textures/models cleanly (`assets/blender/build.py`) with zero orphan files.
2. Run `python tools/verify_seams.py` — MUST PASS.
3. Run `powershell -File tools/verify_project.ps1` — MUST PASS with 0 errors (add a regression assertion for each gameplay/physics fix!).
4. Run `powershell -File tools/capture_proofs.ps1` including dedicated close-up proof camera angles targeting every single fix above, and **visually inspect every rendered PNG** before reporting done.
