# skill-3d

Parametric marker organizer built with [build123d](https://build123d.readthedocs.io/).
Designed for **Guangna Acrylic Paint Markers, 488 Colors** (Direct-Liquid Ink Control System).

![Preview](data/preview.png)

## Idea

Fitting all 488 markers vertically — so you can still grab them by hand — is impossible in the original case. So:

- one box holds **165 markers** — 11 × 15 grid, Ø12 mm holes;
- **2 boxes = 330 markers** fit tightly in the case;
- block and lid print separately, the lid snaps into the block.

## Parts

| File                | Part                                         | Output              |
| ------------------- | -------------------------------------------- | ------------------- |
| `elements/block.py` | Block 175 × 235 × 86.8 mm with inner lattice | `output/block.step` |
| `elements/lid.py`   | Lid 175 × 235 mm, insert with snap bumps     | `output/lid.step`   |

Key parameters:

- block walls — 2 mm;
- inner lattice: 1.2 mm ribs, 15 mm tall, aligned with the lid holes;
- lid: 165 holes Ø12 mm, 6 mm insert (0.3 mm clearance), 5 snap bumps per side;
- total assembled height — 90 mm;
- 2 boxes side by side = 350 × 235 mm footprint.

## Build

```bash
./scripts/init.sh   # installs uv (if missing) and syncs dependencies
./scripts/build.sh  # builds block + lid, STEP files go to output/
```

Both scripts open a 3D preview (requires VS Code + OCP CAD Viewer).

## Printing

- Import both STEP files into Bambu Studio on separate plates (block and lid).
- The lid is exported as a `Compound` without fuse — OCC chokes on the union, the slicer merges overlapping solids at slicing time.
