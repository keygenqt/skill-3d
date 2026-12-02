from pathlib import Path

from build123d import *
from ocp_vscode import show, set_defaults, Camera

set_defaults(reset_camera=Camera.KEEP)

OUTPUT_DIR = Path(__file__).parent.parent / "output"

size_x = 175.0       # half: 1x2 tiles form the 350x235 footprint
size_y = 235.0
grid_x = 11
grid_y = 15
wall = 2.0
lid_thickness = 3.2
insert_height = 6.0
clearance = 0.3      # total gap so the insert slides freely
rim_wall = 3.0
bump_radius = 0.8
bump_protrusion = 0.5
hole_diameter = 12.0
hole_margin = 1.0    # gap between hole edge and rim inner face
bump_count = 5       # per side
grid_rib = 0.8       # underside stiffener grid thickness
grid_height = 4.0    # underside stiffener grid height
fuse_overlap = 1.0   # rim/grid sink into the plate and rim walls

inner_x = size_x - 2 * wall
inner_y = size_y - 2 * wall
insert_size_x = inner_x - clearance
insert_size_y = inner_y - clearance
# Hole field pitch: holes inset from the rim inner face
pitch_x = 2 * (insert_size_x / 2 - rim_wall - hole_margin - hole_diameter / 2) / (grid_x - 1)
pitch_y = 2 * (insert_size_y / 2 - rim_wall - hole_margin - hole_diameter / 2) / (grid_y - 1)


def build_plate() -> Part:
    """Top plate flush with block outer walls, with marker holes."""
    with BuildPart() as plate:
        with Locations((0, 0, insert_height + lid_thickness / 2)):
            Box(size_x, size_y, lid_thickness)
        hole_centers = [((i - (grid_x - 1) / 2) * pitch_x,
                         (j - (grid_y - 1) / 2) * pitch_y)
                        for i in range(grid_x) for j in range(grid_y)]
        # 1 mm below plate bottom: no coplanar faces in the cut
        with Locations(*[(x, y, insert_height - 1.0 + 1.5 * lid_thickness)
                         for x, y in hole_centers]):
            Cylinder(hole_diameter / 2, lid_thickness * 3, mode=Mode.SUBTRACT)
    return plate.part


def build_rim() -> Part:
    """Hollow rim pressing into the cavity."""
    with BuildPart() as rim:
        Box(insert_size_x, insert_size_y, insert_height + fuse_overlap,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
        Box(insert_size_x - 2 * rim_wall, insert_size_y - 2 * rim_wall, insert_height + fuse_overlap,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    return rim.part


def build_bumps() -> Part:
    """Snap bumps protruding outward, pressed against the block cavity walls."""
    bump_off_x = insert_size_x / 2 - (bump_radius - bump_protrusion)
    bump_off_y = insert_size_y / 2 - (bump_radius - bump_protrusion)
    bump_locations = []
    for sign in (-1, 1):
        for k in range(bump_count):
            x_off = (k - (bump_count - 1) / 2) * (inner_x / bump_count)
            y_off = (k - (bump_count - 1) / 2) * (inner_y / bump_count)
            bump_locations.append((x_off, sign * bump_off_y, insert_height / 2))
            bump_locations.append((sign * bump_off_x, y_off, insert_height / 2))
    with BuildPart() as bumps:
        with Locations(*bump_locations):
            Sphere(bump_radius)
    return bumps.part


def build_grid() -> Part:
    """Underside stiffener grid between hole rows."""
    with BuildPart() as grid:
        # Ends sink into the rim walls, tops fused into the plate
        grid_len_x = insert_size_x - 2 * rim_wall + 2 * fuse_overlap
        grid_len_y = insert_size_y - 2 * rim_wall + 2 * fuse_overlap
        grid_z = insert_height - grid_height / 2 + fuse_overlap / 2
        grid_x_lines = [(i - (grid_x - 1) / 2 + 0.5) * pitch_x
                        for i in range(grid_x - 1)]
        grid_y_lines = [(j - (grid_y - 1) / 2 + 0.5) * pitch_y
                        for j in range(grid_y - 1)]
        with Locations(*[(x, 0, grid_z) for x in grid_x_lines]):
            Box(grid_rib, grid_len_y, grid_height + fuse_overlap)
        with Locations(*[(0, y, grid_z) for y in grid_y_lines]):
            Box(grid_len_x, grid_rib, grid_height + fuse_overlap)
    return grid.part


plate = build_plate()
rim = build_rim()
grid = build_grid()
bumps = build_bumps()

show(plate, rim, grid, bumps, alphas=[0.75, 0.75, 1.0, 1.0],
     colors=["green", "steelblue", "orange", "steelblue"])

# No fuse: OCC chokes on the union, Bambu unions overlapping parts at slicing
final_lid = Compound(children=[plate, rim, grid, bumps])
print("solids:", len(final_lid.solids()), "volume:", round(final_lid.volume))
export_step(final_lid, OUTPUT_DIR / "lid.step")
