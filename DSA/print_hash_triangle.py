"""Print a hollow, centered diamond outline using the requested row count."""


def print_triangle(rows):
    if rows < 0:
        raise ValueError("rows must be non-negative")
    half = (rows - 1) // 2
    for row in range(rows):
        level = min(row, rows - row - 1)
        width = 2 * level + 1
        indent = half - level
        if width == 1:
            line = "#"
        else:
            line = "#" + " " * (width - 2) + "#"
        print(" " * indent + line)


if __name__ == "__main__":
    print_triangle(7)
