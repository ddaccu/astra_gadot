# New sector (four separate chats)

One chat per stage. Each stage ends with a green `tools/verify_project.ps1`, closeups and a commit. Do not start a stage while the previous one has open defects. A whole sector in one prompt makes the model rush every part of it.

```text
Sector: <id>, <name>. Stage <1|2|3|4> only. Bounds and sockets: world/master_plan.json.
Reference photos attached: <real place>.
What the player does here: <one sentence>.
```

**Stage 1, ground and route.** Add the sector to `world/master_plan.json` with reciprocal sockets (same position within 2 mm, same height within 1 mm, opposite normals, same width). Build terrain, roads and collision in plain shapes. Add a headless test that walks and drives the main route. Nothing decorative.

**Stage 2, masses.** Building shells, walls, stairs. Walls that turn are one `masonry.run()` path. Doorways at least 1.30 x 2.15 m. Shoot every outer corner with `tools/closeups.ps1`.

**Stage 3, dressing.** Ground cover, rocks, trees, signs, lamps. Order missing props first with `06_new_prop.md`, then place library props with JSON rows. Keep 1.4 m around the middle of every walkway free.

**Stage 4, life.** Residents, routines, sound zones, one enterable room. Add plates for day, dusk and night to `tools/plates.json`. Compare with the photos and list what still differs. Test that the sector unloads without orphans.
