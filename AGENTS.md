# Money bag: notes for AI agents

One small sewn bag in three resting shapes, each with a cord. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. If `asset-format` is beside this folder, it's `../asset-format/AGENT_GUIDE.md`. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `<collection>.json` | One recipe for each: every setting, part and position. **These are the masters** |
| `<collection>.blend` | The adjustable assemblies, built from the recipes. Don't edit them by hand |
| `asset.json` | The version, and which other repositories it needs |

## What to rely on

- **Collections:** `Tied money bag`, `Open money bag` and `Slumped money bag`.
- **Origin:** each has an empty with the same name, under the middle of the coins, at table level. Every piece is its child.
- **Direction:** the front, with the knot, faces -Y. The slumped bag's mouth is towards +Y.
- **Objects:** `<collection>, bag` and `<collection>, cord`.
- **Only the tied bag's cord looks at another piece.** Lay on surface fits its loose ends to the bag. There are no drivers, constraints or physics.
- **Attributes:** `grime`, `tone`, `cavity` and `wear`, all on points, 0 to 1.
- **UVs:** `UVMap`, where 1 unit is 1 metre of cloth when **Weave** is 1.

## Known traps

- **The cords are fitted at Size 1.** Scale the empty to resize everything.
- **Background has no stitches, hem or creases.**
- **Ready-made versions aren't stored here.** Build them with `--make`, and don't commit them.

## Change it

Edit the recipes, then follow the shared guide. Check the knot, and that the cord doesn't sink into the cloth.
