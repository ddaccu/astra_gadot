# New room or enterable building

```text
Room: <id> in sector <id>. Door at <x, y, z>, yaw <deg>. Size <w x d x h m>.
Who lives or works here, and what were they doing five minutes ago?
Reference photo attached.

1. Shell only in assets/blender/<name>.py: walls as one masonry.sweep path, floor,
   ceiling, windows, built-in joinery, colliders. No movable object in this file.
2. "interiors" entry in the sector JSON: id, model, door, seats, lamps, props.
3. List the props the room needs. Reuse library props first. Stop and give me the
   list of missing ones, so I can order them with 06_new_prop.md.
4. Place props as rows [id, x, y, z, yaw]. Group them by what the person does there:
   cooking, reading, resting. Leave some surfaces empty. Vary spacing and yaw, never
   a cloned row.
5. tools/verify_project.ps1, then closeups from the door, the seat, the window and
   every corner, by day and at night.
```
