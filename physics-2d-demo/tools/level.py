"""The shape of the level: which cell is what. The sizes are those that the
scripts, the tests and the physics count on."""

from painting.ground import DOWN, PERIOD, UP, UP_HIGH, UP_LOW, Cell

WIDTH, HEIGHT = 64, 14
# The walls go on this far to the sides, for wide windows.
BEYOND = 8
RIVER = (38, 50)
LIFT = (51, 54)
PLANKS = [(3, 7), (20, 24)]
PLANK_ROW = 6
# No grass over the button.
BARE = (25, 26)


def ground():
    """Every cell of the ground, by place."""
    cells = {}

    def column(x, height, top=None, material="earth"):
        for y in range(height):
            cells[x, y] = Cell(material)
        if top:
            cells[x, height - 1] = Cell(material, *top)

    for x in range(WIDTH):
        column(x, 3)
    for x in range(-BEYOND, 2):
        column(x, HEIGHT)
    # The hill: a gentle foot, then steep, flat on top.
    column(8, 4, UP_LOW)
    column(9, 4, UP_HIGH)
    column(10, 5, UP)
    column(11, 6, UP)
    for x in (12, 13, 14):
        column(x, 6)
    for i, x in enumerate((15, 16, 17)):
        column(x, 6 - i, DOWN)
    # The tower over the door.
    for x in (29, 30):
        for y in range(6, HEIGHT):
            cells[x, y] = Cell("stone")
    # The bed of the river, and the notch the lift rests in.
    for x in range(*RIVER):
        del cells[x, 1], cells[x, 2]
        cells[x, 0] = Cell("mud")
    for x in range(*LIFT):
        del cells[x, 2]
    # The bank on the other side.
    for x in range(LIFT[1], WIDTH):
        column(x, 8)
    for x in range(62, WIDTH + BEYOND):
        column(x, HEIGHT)
    return cells


def around(cells, x, y):
    """The 3 x 3 cells around a place. The ground goes on outside the level."""
    def at(cx, cy):
        inside = min(max(cx, -BEYOND), WIDTH + BEYOND - 1), min(max(cy, 0), HEIGHT - 1)
        return cells.get(inside)
    return {(dx, dy): at(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}


def phase(x, y):
    return x % PERIOD, y % PERIOD
