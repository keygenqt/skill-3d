from pathlib import Path

from build123d import *
from ocp_vscode import show, set_defaults, Camera

set_defaults(reset_camera=Camera.KEEP)

OUTPUT_DIR = Path(__file__).parent.parent / "output"

size = 30.0
wall = 1.0
rib = 1.6
grid_count = 4

# Outer shell with open top face
with BuildPart() as shell:
    Box(size, size, size)
    top_face = shell.faces().sort_by(Axis.Z)[-1]
    offset(amount=-wall, openings=top_face)

# Internal lattice grid
inner_size = size - 2 * wall
step = inner_size / grid_count

with BuildPart() as lattice:
    # Posts: 1 mm into floor, up to the top grid layer
    post_bottom = -inner_size / 2 - 1.0
    post_top = -inner_size / 2 + (grid_count - 1) * step + rib / 2
    post_height = post_top - post_bottom
    post_center = (post_top + post_bottom) / 2

    for z_idx in range(1, grid_count):
        z_pos = -inner_size / 2 + z_idx * step
        for i in range(1, grid_count):
            offset_pos = -inner_size / 2 + i * step
            # +wall anchors beam ends 1 mm into side walls
            with Locations((0, offset_pos, z_pos)):
                Box(inner_size + wall, rib, rib)
            with Locations((offset_pos, 0, z_pos)):
                Box(rib, inner_size + wall, rib)

    # Vertical posts at all beam intersections
    for i in range(1, grid_count):
        for j in range(1, grid_count):
            x_pos = -inner_size / 2 + i * step
            y_pos = -inner_size / 2 + j * step
            with Locations((x_pos, y_pos, post_center)):
                Box(rib, rib, post_height)

show(shell, lattice, alphas=[0.25, 1.0], colors=["steelblue", "orange"])

# Union into a single solid for Bambu Studio export
final_part = shell.part + lattice.part
OUTPUT_DIR.mkdir(exist_ok=True)
export_step(final_part, OUTPUT_DIR / "grid_cube.step")
