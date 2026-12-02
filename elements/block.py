from pathlib import Path

from build123d import *
from ocp_vscode import show, set_defaults, Camera

set_defaults(reset_camera=Camera.KEEP)

OUTPUT_DIR = Path(__file__).parent.parent / "output"

size_x = 175.0       # half: 1x2 tiles form the 350x235 footprint
size_y = 235.0
grid_x = 11          # keep in sync with lid.py
grid_y = 15
wall = 2.0
rib = 1.2
total_height = 90.0  # block + lid
lid_thickness = 3.2

# Lid rim/hole constants; keep in sync with lid.py
clearance = 0.3
rim_wall = 3.0
hole_diameter = 12.0
hole_margin = 1.0
fuse_overlap = 1.0   # beam ends sink into the frame walls

block_height = total_height - lid_thickness

inner_x = size_x - 2 * wall
inner_y = size_y - 2 * wall
inner_z = block_height - 2 * wall
rib_z = 15.0  # tall grid beams, 1 mm sunk into the floor for a solid union
grid_z = -inner_z / 2 - 1.0 + rib_z / 2

insert_size_x = inner_x - clearance
insert_size_y = inner_y - clearance
# Pitch of the printed lid's hole field
lid_pitch_x = (insert_size_x - 2 * rim_wall - 2 * hole_margin - hole_diameter) / (grid_x - 1)
lid_pitch_y = (insert_size_y - 2 * rim_wall - 2 * hole_margin - hole_diameter) / (grid_y - 1)


def build_box() -> Part:
    """Outer shell with open top face."""
    with BuildPart() as box:
        Box(size_x, size_y, block_height)
        top_face = box.faces().sort_by(Axis.Z)[-1]
        offset(amount=-wall, openings=top_face)
    return box.part


def build_grid() -> Part:
    """Tall lattice: rim frame mirroring the lid, beams between hole rows."""
    with BuildPart() as grid:
        # Perimeter frame with the lid rim footprint, sunk 1 mm into the floor
        with Locations((0, 0, grid_z)):
            Box(insert_size_x, insert_size_y, rib_z)
        # Cut 1 mm past top and bottom: no coplanar faces in the subtract
        with Locations((0, 0, grid_z)):
            Box(insert_size_x - 2 * rim_wall, insert_size_y - 2 * rim_wall, rib_z + 2,
                mode=Mode.SUBTRACT)
        # Beams between the printed lid's hole rows, ends sunk into the frame
        beam_x = [(k + 0.5) * lid_pitch_x for k in range(-grid_x // 2, grid_x // 2)]
        beam_y = [(k + 0.5) * lid_pitch_y for k in range(-grid_y // 2, grid_y // 2)]
        beam_len_x = insert_size_x - 2 * rim_wall + 2 * fuse_overlap
        beam_len_y = insert_size_y - 2 * rim_wall + 2 * fuse_overlap
        for x_pos in beam_x:
            with Locations((x_pos, 0, grid_z)):
                Box(rib, beam_len_y, rib_z)
        for y_pos in beam_y:
            with Locations((0, y_pos, grid_z)):
                Box(beam_len_x, rib, rib_z)
    return grid.part


box = build_box()
grid = build_grid()

show(box, grid, alphas=[0.75, 1.0], colors=["steelblue", "orange"])

# Union into a single solid for Bambu Studio export
final_part = box + grid
OUTPUT_DIR.mkdir(exist_ok=True)
export_step(final_part, OUTPUT_DIR / "block.step")
