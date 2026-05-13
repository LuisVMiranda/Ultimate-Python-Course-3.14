# Optimizing Collision And Render Work

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Reduce collision checks by grouping objects into grid cells.
- Explain why fewer checks can matter more than clever math.
- Track dirty tiles so rendering work can focus on changed areas.
- Preserve game correctness while improving update cost.

## 🧠 Layman Explanation

If you lose your keys in one room, you do not search every room in the building. You search nearby. Collision optimization uses the same idea: only compare objects that could realistically touch.

> Key mental model: first reduce unnecessary work; only then make the remaining work faster.

## 🌍 Why This Matters

Naive collision loops are fine for tiny games. As enemies, coins, bullets, and walls grow, comparing everything with everything can waste the frame budget. Rendering has a similar problem: redrawing unchanged debug tiles or rebuilding unchanged text can cost time without changing what the player sees.

| Problem | Simple Version | Scalable Habit |
|---|---|---|
| Collision checks | Every actor against every tile | Nearby cells only |
| Static backgrounds | Redraw every generated tile | Cache or redraw changed areas |
| Debug overlays | Rebuild every string | Update when values change |
| Optimization safety | Manual play only | Tests compare old and new behavior |

## 📚 Concept Walkthrough

A spatial grid divides the world into cells. Each obstacle belongs to one or more cells. When an actor moves, the game checks only obstacles in nearby cells. For beginner rectangular worlds, this is easier to understand than advanced trees or physics engines.

## 💻 Code Example

```python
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
```

The spatial grid example is intentionally conservative. It checks neighboring cells so objects near cell edges still find nearby obstacles.

## ⚠️ Common Mistakes

- Optimizing collision before object counts justify it.
- Checking only the current cell and missing objects near cell borders.
- Rebuilding the spatial grid every frame even when obstacles did not move.
- Changing collision behavior without tests.
- Making render optimization depend on private graphics-driver details.

## 💡 Reminder

The best beginner optimization is often "do less unnecessary work."

## 🧼 Clean-Code Lens

- Keep `overlaps()` as the trusted collision truth.
- Build spatial indexes after loading or changing level geometry.
- Use clear cell-size constants.
- Test optimized checks against simple checks.
- Treat render dirty sets as hints, not game rules.

## 🧪 Practice Tasks

1. Write a simple `collides_naive()` and compare it with `collides_with_grid()`.
2. Add a test for an actor near a cell boundary.
3. Update `dirty_tiles()` to report changed tile symbols too.
4. Explain when a spatial grid is unnecessary.
5. Sketch how pygame dirty rectangles could use changed tile positions.

## ✅ Knowledge Check

1. What does a spatial grid reduce?
2. Why does `nearby_cells()` include neighboring cells?
3. Why should `overlaps()` remain small and trusted?
4. What does a dirty tile represent?
5. Why should optimized collision be compared with simple collision?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  LOOK AT: unnecessary comparisons
END

CHECK 2
BEGIN
  WATCH: cell edge, large object, nearby wall
END

CHECK 3
BEGIN
  PROTECT: one collision definition, easy tests
END

CHECK 4
BEGIN
  CONSIDER: changed row, changed column, redraw hint
END

CHECK 5
BEGIN
  VERIFY: same behavior, fewer checks
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: built-in zip](https://docs.python.org/3.14/library/functions.html#zip)
- [pygame-ce documentation: Surface.blits and rendering performance notes](https://pyga.me/docs/ref/surface.html#pygame.Surface.blits)

## 🧭 Takeaways

- Collision cost often improves by checking fewer candidates.
- Dirty render data should describe changed visuals, not drive game truth.
- Tests protect behavior while performance changes evolve.
