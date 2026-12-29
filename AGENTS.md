# Money bag: notes for AI agents

One small sewn bag in three resting shapes, each with a cord. `README.md` explains it to people. This file covers what you need to use or change it.

## Files

| File | What it is |
|---|---|
| `<collection> - Hero.blend` | One bag each, as plain meshes |
| `Money bag - Standard.blend`, `- Background.blend` | All three, as plain meshes |
| `Money bag.blend` | All three, with every modifier kept |
| `source/money_bag.py` | The bag's node group, and the paths of the cords. **This is the master** |
| `source/drape.py`, `drape.json` | The simulation behind the three shapes, and its results |
| `source/build.py` | Rebuilds every `.blend` here |
| `asset.json` | The version, and which other repositories this needs, at the exact versions used. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Money bag - Standard.blend", link=False) as (src, dst):
    dst.collections = ["Tied money bag"]
bpy.context.scene.collection.children.link(dst.collections[0])
bpy.data.objects["Tied money bag"].location = (0, 1, 0)
```

- **Keep the folders** listed under `open` in `asset.json` beside this one, or it has no materials.

## What to rely on

- **Collections:** `Tied money bag`, `Open money bag` and `Slumped money bag`.
- **Origin:** each has an empty with the same name, under the middle of the coins, at table level. Every piece is its child.
- **Direction:** the front, with the knot, faces -Y. The slumped bag's mouth is towards +Y.
- **Objects:** `<collection>, bag` and `<collection>, cord`. `Money bag.blend` also has a hidden `<collection>, resting shape`, which the bag reads.
- **Nothing is automatic between pieces.** There are no drivers, constraints or physics. The bag only reads its own resting shape.
- **Attributes:** `grime`, `tone`, `cavity` and `wear`, all on points, 0 to 1.
- **UVs:** `UVMap`, where 1 unit is 1 metre of cloth when **Weave** is 1.

## Known traps

- **Standard and Background have all three at the origin.** Append one collection, not the whole file.
- **Never delete or edit a resting shape.** Its points have to stay in order, 168 round and 127 up.
- **The cords are fitted at Size 1.** Scale the empty to resize everything.
- **`AROUND`, `UP`, `NECK`, `WIDTH` and `HEIGHT`** in `money_bag.py` repeat numbers in `drape.py`. Change both together, then simulate all three shapes.
- **Simulating again gives the same folds** in Blender 5.3 on the same computer. Elsewhere they may differ, so look at the result. The tied shape has its own settings, marked `TIED`, because the open bag collapses with them.
- **Background has no stitches, hem or creases.**

## Change it

1. Edit `source/money_bag.py`.
2. Get every repository it needs with `asset_tool.py fetch money-bag --build`.
3. For new folds, run `source/drape.py` for that shape. Its first lines say how.
4. Run `blender -b --factory-startup --python-exit-code 1 -P source/build.py`. It stops if any surface has gaps.
5. Render the knot, the hem and the bottom, and look for the cord sinking into the cloth.
6. Keep collection names, object names and origins the same, because other scenes depend on them. If one has to change, make it a new major version.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
