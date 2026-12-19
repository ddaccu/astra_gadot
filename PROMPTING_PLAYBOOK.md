# GPT-6.3 Astra / Codex — 3D Game Prompting Playbook

Battle-tested rules for directing GPT-6.3 Astra in OpenAI Codex to produce **cohesive, non-slop, high-craft 3D games** in Godot 4.8 + Blender 5.0.

---

## 1. The Golden Architecture of a Session

### DO:
- **1 Focused Pass = 1 Fresh Codex Chat.**
  Long multi-hour chats accumulate stale assumptions and start slapping patches on patches. Finish one clean milestone → visually audit → `git commit` + `git tag` → open a fresh chat for the next pass.
- **Keep `AGENTS.md` under 45 lines.**
  Put stable laws in `AGENTS.md` and deep domain craft rules in `.agents/skills/*/SKILL.md`. Astra reads lean indexes accurately and forgets rules buried in 600-line prompt walls.
- **Lock Look-Dev BEFORE Scaling World Size.**
  Never build a 10-sector map while your water, lighting, textures, and foliage still look rough. Build ONE tiny postcard-worthy vertical slice first, polish its shared shaders/textures/props to film quality, tag `phase-1-gold`, and THEN scale.
- **Separate Craft Domains Into Dedicated Passes:**
  - World/Architecture pass ≠ Character Art pass ≠ Audio/UI/Gameplay pass.
  - When you mix "build 5 rigged anime characters + 3rd-person camera + ambient audio + 4 interactables" into one prompt, the model rushes the characters to finish the checklist. Dedicated passes produce 3× higher craft.
- **Require Automated Visual Proof Plates (`captures/proof_*.png`).**
  Every prompt MUST name the exact new camera angles to render in real GPU Forward+ (`proof_XX_*.png`) and instruct the agent to **inspect the rendered images before claiming done**.
- **Include Concrete Quantitative Constraints Instead of Vague Adjectives:**
  - Bad: *"Make nice clouds, good water, clean walls, and realistic doors."*
  - Good: *"Cloud banks keep `height >= 0.45 * width` and leave 60%+ open sky; water uses one unified onshore drift vector + `hint_depth_texture` foam (`depth < 0.75 m`); wall/railing segments overlap by `>= 0.04 m`; interior trims separate by `>= 0.008 m`; doorways have `>= 1.30 × 2.15 m` clear opening."*

### DO NOT:
- **Do NOT use heavy multi-agent ticket bureaucracy (Beads / 10-slice ceremony) for solo 3D indie dev.**
  It burns 60–90 minutes on process paperwork and encourages agents to pass fake box-geometry slices just to close tickets.
- **Do NOT prematurely handicap the project with Mobile/WebGL/iPad budgets on Day 1.**
  If a hard gate fails at `500k` primitives or `300` draw calls, Astra will silently slash cylinder segments to 8 sides, strip grass density, shrink shadow distance to 26 m, and flatten water. Build PC `Forward+` first; optimize/LOD for mobile as a separate port pass later.
- **Do NOT build a large 3D open world in single-file Three.js/HTML.**
  Browser single-file demos hit a wall fast (no real scene graph, fragile physics, poor asset pipeline, spaghetti patches). Use **Godot 4.8 + Blender 5.0 `.glb` + JSON**.
- **Do NOT ask the model to "fix it with a patch" when a root architectural cause is visible.**
  Always name the root cause (e.g., *"tile `3` in `paint.py` is non-seamless"* or *"ATTENUATION is passed through a sharp toon smoothstep"*) and instruct a clean rebuild of the source generator/shader.

---

## 2. How to Structure Every Codex Prompt

Every effective prompt follows the exact same 5-block skeleton (~70–130 lines, crisp English):

1. **Context & Locked Wins (5 lines):**
   - Tell Astra to read `AGENTS.md` and the relevant `SKILL.md` files.
   - Explicitly list what ALREADY works and **MUST NOT regress** (*"DO NOT touch cats, clouds, water, or Sector 1"*).
2. **Exact Scope (3–5 numbered sections):**
   - Name the exact target files (`assets/blender/...`, `scripts/...`, `shaders/...`, `world/sectors/...`).
   - State measurable acceptance criteria (dimensions, overlap, clearance, animation clips, data-driven JSON schema).
3. **Explicit Anti-Patterns ("NEVER do X"):**
   - Call out the exact failure modes you want prevented (e.g., *"NEVER place lamps within 1.4 m of walkway centerlines"*, *"NEVER leave a white sclera gap above the iris"*, *"NEVER hardcode `if id == 'sector_name'` in GDScript"*).
4. **Automated Verification Contract:**
   - `python tools/verify_seams.py`
   - `powershell -File tools/verify_project.ps1` (plus 1 new targeted headless test for the new feature!)
   - `powershell -File tools/capture_proofs.ps1` (naming the exact new proof PNGs to inspect!)
5. **Visual Self-Critique Requirement:**
   - Require the agent to inspect every new PNG close-up and refine before declaring pass.

---

## 3. The Human-in-the-Loop QA Workflow That Actually Catches Bugs

Automated proofs from fixed aerial cameras catch ~70% of issues — **the remaining 30% only show up at player eye-level!**
After every major Codex pass:
1. Launch directly via `PLAY_GAME.bat` (standalone Godot window — avoids Godot Editor re-import tab conflicts).
2. Walk/ride through the new area at eye-level and screenshot anything jarring (clipping benches, pole-in-walkway, seabed drop-offs, tile seams, night bloom, face close-ups).
3. Root-cause each screenshot to exact file + line number BEFORE writing the fix prompt.
4. Lock every newly discovered general rule into `AGENTS.md` / `SKILL.md` so it **never reappears in Sectors 3–50**.
5. `git commit` + `git tag phase-X-gold` once clean!
