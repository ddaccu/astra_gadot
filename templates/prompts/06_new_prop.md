# New props (one to three per request)

Attach one reference photo per prop. Copy, fill in, send.

```text
Add to the prop library: <id>, <id>, <id>.
Label: <what the game calls it>. Place: <floor|table|shelf>. Real size: <w x h x d cm>.
Reference photo attached.

1. Check world/library/props.json for something that can be reused as a variant.
2. From the photo list: the silhouette, every joint between parts, and at least
   five small surface details (edge wear, seams, stitching, screws, labels, stains).
3. Draw each prop in assets/blender/props/ with @prop. Follow "Shape recipe" in the
   blender-assembly skill.
4. build.py -- props <ids>, then python tools/verify_library.py.
5. powershell -File tools/prop_sheet.ps1 -Ids <ids>. Put the portrait next to the
   photo, name what still differs, repair it, shoot again.

Do not touch any room. Show me the final portrait sheet.
```
