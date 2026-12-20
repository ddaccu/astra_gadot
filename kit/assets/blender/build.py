"""Rebuild models. Same input, same bytes: an unrelated .glb in git status means
that you changed shared code.

    blender -b --factory-startup --python-exit-code 1 -P assets/blender/build.py -- [group ...]
    ... -- props mug_red      one group can take the ids of single props
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import example_yard  # noqa: E402
import props  # noqa: E402
from mesh_kit import Batch  # noqa: E402

# group: {model name: draw function}
GROUPS = {
    'example': {'example_yard': example_yard.yard, 'example_table': example_yard.table},
}

asked = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
ids = [a for a in asked if a not in GROUPS and a != 'props']
assert 'props' in asked or not ids, ('Unknown group', ids, ['props', *GROUPS])
for group, models in GROUPS.items():
    if group in asked or not asked:
        for name, draw in models.items():
            model = Batch(name)
            draw(model)
            model.export()
if 'props' in asked or not asked:
    props.build(ids)
