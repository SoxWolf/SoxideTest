"""Writes the text files of the demo, laid out for reading."""


def text(value):
    return '"' + value + '"'


def number(value):
    return repr(round(float(value), 4))


def pair(value):
    return f"({number(value[0])}, {number(value[1])})"


def chunks(cells, size=32):
    """The `chunks` of a tilemap layer: rows from the top down, `.` for none."""
    out = []
    for cx, cy in sorted({(x // size, y // size) for x, y in cells}):
        rows = []
        for y in range(size - 1, -1, -1):
            row = [str(cells.get((cx * size + x, cy * size + y), ".")) for x in range(size)]
            while row and row[-1] == ".":
                row.pop()
            rows.append(" " * 20 + text(" ".join(row)) + ",\n")
        out.append(f"                ({cx}, {cy}): [\n{''.join(rows)}                ],\n")
    return "".join(out)


def tilemap(tileset, cell_size, layers):
    """`layers` are `(name, fields, cells)`, back to front."""
    out = [f"(\n    tileset: {text(tileset)},\n    cell_size: {pair(cell_size)},\n    layers: [\n"]
    for name, fields, cells in layers:
        lines = "".join(f"            {key}: {value},\n" for key, value in fields.items())
        out.append(f"        (\n            name: {text(name)},\n{lines}            chunks: {{\n{chunks(cells)}            }},\n        ),\n")
    out.append("    ],\n)\n")
    return "".join(out)


def entity(fields, template=None):
    """An instance of a scene."""
    if template:
        inside = ", ".join(f"{key}: {value}" for key, value in fields.items())
        return f"        (asset_path: Some({text(template)}), overrides: ({inside})),\n"
    lines = "".join(f"                {key}: {value},\n" for key, value in fields.items())
    return f"        (\n            overrides: (\n{lines}            ),\n        ),\n"


def place(at, z, scale=(1.0, 1.0), turn=0.0):
    return f"Some((translation: {pair(at)}, rotation: {number(turn)}, scale: {pair(scale)}, z: {number(z)}))"


def sprite(picture, size, anchor=(0.5, 0.5), flip=False, color=None):
    extra = ", flip: (true, false)" if flip else ""
    tint = color or (1.0, 1.0, 1.0, 1.0)
    return (f"Some((texture_path: {text(picture)}, size: Some({pair(size)}), anchor: {pair(anchor)}, "
            f"filter: Linear{extra}, color: ({', '.join(number(v) for v in tint)})))")
