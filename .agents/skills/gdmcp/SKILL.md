---
name: gdmcp
description: Use the installed gdmcp CLI to inspect, edit, run, and debug a Godot project without loading the complete Godot MCP tool catalog.
---

# gdmcp (Progressive Discovery CLI for Godot 4)

Use `gdmcp` from the shell for operations that require the running Godot editor (`addons/godot_mcp` on port `9080`).

## Quick Start
```bash
gdmcp --json doctor
gdmcp --json editor state
```

## Preferred Narrow Domain Commands
```bash
gdmcp --json scenes current
gdmcp --json scenes list --limit 20
gdmcp --json scenes tree --depth 4
gdmcp --json nodes list --limit 20
gdmcp --json nodes get /root/Main/Player --fields position,visible
gdmcp --json scripts list --limit 20
gdmcp --json scripts read res://scripts/player.gd --lines 1:200
gdmcp --json project settings --filter rendering/
gdmcp --json debug logs --limit 50
gdmcp --json runtime tree --depth 4
```

## Rules
- Always pass `--json` for programmatic inspection.
- Prefer narrow domain commands over raw `tool-call`; never dump the complete catalog.
- Bound outputs with `--limit`, `--depth`, `--fields`, `--lines`, or `--max-bytes`.
- For automated verification and headless testing, prefer `godot --headless --script ...` and GPU `--capture-proofs` scripts so tests run cleanly even when the Godot Editor is closed.
