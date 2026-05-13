from dataclasses import dataclass


@dataclass(frozen=True)
class Box:
    left: int
    top: int
    width: int
    height: int

    @property
    def right(self) -> int:
        return self.left + self.width

    @property
    def bottom(self) -> int:
        return self.top + self.height


def overlaps(left: Box, right: Box) -> bool:
    return (
        left.left < right.right
        and left.right > right.left
        and left.top < right.bottom
        and left.bottom > right.top
    )


def cell_for(box: Box, cell_size: int) -> tuple[int, int]:
    if cell_size <= 0:
        raise ValueError("cell_size must be positive")
    return (box.left // cell_size, box.top // cell_size)


def build_spatial_grid(obstacles: list[Box], cell_size: int) -> dict[tuple[int, int], list[Box]]:
    grid: dict[tuple[int, int], list[Box]] = {}
    for obstacle in obstacles:
        grid.setdefault(cell_for(obstacle, cell_size), []).append(obstacle)
    return grid


def nearby_cells(box: Box, cell_size: int) -> list[tuple[int, int]]:
    base_x, base_y = cell_for(box, cell_size)
    return [
        (base_x + dx, base_y + dy)
        for dy in (-1, 0, 1)
        for dx in (-1, 0, 1)
    ]


def collides_with_grid(actor: Box, grid: dict[tuple[int, int], list[Box]], cell_size: int) -> bool:
    for cell in nearby_cells(actor, cell_size):
        for obstacle in grid.get(cell, []):
            if overlaps(actor, obstacle):
                return True
    return False


def dirty_tiles(before: tuple[str, ...], after: tuple[str, ...]) -> set[tuple[int, int]]:
    if len(before) != len(after):
        raise ValueError("levels must have the same height")
    changed: set[tuple[int, int]] = set()
    for row_index, (old_row, new_row) in enumerate(zip(before, after, strict=True)):
        if len(old_row) != len(new_row):
            raise ValueError("levels must have the same width")
        for column_index, (old_tile, new_tile) in enumerate(zip(old_row, new_row, strict=True)):
            if old_tile != new_tile:
                changed.add((row_index, column_index))
    return changed


if __name__ == "__main__":
    walls = [Box(0, 0, 16, 16), Box(96, 96, 16, 16), Box(160, 0, 16, 16)]
    grid = build_spatial_grid(walls, cell_size=32)
    print(collides_with_grid(Box(4, 4, 12, 12), grid, cell_size=32))
    print(dirty_tiles(("P..", "..."), (".P.", "...")))
