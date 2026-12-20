# New mechanic

```text
Mechanic: <one sentence, what the player does and feels>.
Player story: <I walk up to ..., press E, ..., then ...>
It starts in <sector/room> with <character or object>.

1. Read docs/ARCHITECTURE.md and .agents/skills/godot-streaming-world/SKILL.md. Reuse the
   Interactable base, the dialogue box and the prop library. Props know their id:
   group "library_props", metadata "prop".
2. Keep rules and state out of the sector scripts. Data in world/, logic in its own
   script, one screen per script file where possible.
3. Before coding, write the test: scripts/tools/<name>_test.gd plays the story with
   real input and checks the result, then leaves the sector and checks for orphans.
   Start from example_test.gd. Wire it into tools/verify_project.ps1.
4. Build the smallest version that can be played from start to end. No settings,
   no second variant, no placeholder buttons.
5. Show me captures of each state, including the empty and the failed state.
```

A sensible order for the everyday systems, one chat each: interaction prompt, sitting, dialogue, resident routines, shop or station picker, rest and time skip, saving, volume and settings.
