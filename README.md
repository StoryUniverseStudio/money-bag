# Money bag

A small sewn canvas money bag for Blender, tied, open or slumped, with a rope cord.

![A slumped, a tied and an open money bag](images/preview.jpg)

- **Real folds:** each shape comes from a cloth simulation of a flat, sewn bag filled with coins
- **Really hollow:** the open one has cloth with thickness, and room inside
- **Sewn:** a folded hem at the mouth, with its own stitches, and seams at the sides and bottom
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

The materials come from other repositories, so those folders have to sit beside this one. This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/money-bag
python3 asset-format/asset_tool.py fetch money-bag
```

Then append one of these collections from the file you need:

| Collection | Size of the bag | Faces at Hero | Standard | Background |
|---|---|---|---|---|
| Tied money bag | 12 cm wide, 19 cm tall | 853,398 | 50,514 | 1,205 |
| Open money bag | 13 cm wide, 9 cm tall | 807,138 | 48,402 | 1,115 |
| Slumped money bag | 12 × 22 cm, 6 cm tall | 807,155 | 48,402 | 1,115 |

| File | For |
|---|---|
| `Tied money bag - Hero.blend`, and the same for Open and Slumped | Close-ups |
| `Money bag - Standard.blend` | Normal shots |
| `Money bag - Background.blend` | Filling a scene |
| `Money bag.blend` | Changing the bags |

Where a file has all three, they sit on top of each other, so append just the one you want. Move or turn it with its empty, which is at table level. The cord is a separate object, so you can move or delete it. Made and tested in Blender 5.3. Older versions haven't been tested.

## Filling it

![An open money bag with silver and gold coins](images/open.jpg)

No coins are included. The ones in the picture are [Coin](https://github.com/StoryUniverseStudio/coin), in [Silver](https://github.com/StoryUniverseStudio/silver) and [Gold](https://github.com/StoryUniverseStudio/gold). The open bag is about 6 cm deep at its lowest edge, so put something under the top layer of coins to hold them up.

## Changing them

Open `Money bag.blend`, select a bag and change the settings in its **Money bag** modifier:

| Setting | What it does |
|---|---|
| Resting shape | Tied, open or slumped |
| Size | 1 is a bag that measures 180 × 270 mm when it's empty and flat |
| Thickness, Hem, Stitch | The cloth, the folded edge, and the distance between stitches |
| Weave | 1 is the canvas at its real size. Higher is finer |
| Seed, Creases, Dirt | Small wrinkles and wear, different for each seed |
| Cloth, Thread | The materials |
| Detail | Hero, Standard or Background |

- **The big folds are saved simulations,** so no setting changes them. For new ones, run `source/drape.py`.
- **The cord doesn't follow the bag.** To resize both, scale the empty instead of using **Size**.
- **The cord has its own settings,** in its **Rope** modifier.

![Close-up of the tied neck at Hero detail](images/close-up.jpg)

## Where the design comes from

It's a plain bag tied with a loose cord, of a kind that suits the 1700s to the 1900s. The size is an estimate, and it isn't a copy of any particular bag.

## What it's made from

| Part | Repository |
|---|---|
| Cloth and thread | [Canvas](https://github.com/StoryUniverseStudio/canvas) |
| Cord | [Rope](https://github.com/StoryUniverseStudio/rope) and [Hemp](https://github.com/StoryUniverseStudio/hemp) |

The boards in the pictures are [Wooden board](https://github.com/StoryUniverseStudio/wooden-board) with [Aged pine](https://github.com/StoryUniverseStudio/wood-pine-aged).

## Rebuilding it

`python3 asset-format/asset_tool.py fetch money-bag --build` gets everything needed. Then, from this folder, run:

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py
```

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and exact versions of what this needs are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The linked canvas and the boards in the pictures use these.

They were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Canvas | Fabric 066 | [ambientCG](https://ambientcg.com/a/Fabric066) | [CC0 Textures](https://cc0-textures.com/t/cc0t-fabric-066) | [8K JPG](https://ambientcg.com/get?file=Fabric066_8K-JPG.zip) |
| Pine boards | Wood 098 | [ambientCG](https://ambientcg.com/a/Wood098) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-098) | [8K JPG](https://ambientcg.com/get?file=Wood098_8K-JPG.zip) |
| Board ends | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are from ambientCG, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.0.0:** first version
