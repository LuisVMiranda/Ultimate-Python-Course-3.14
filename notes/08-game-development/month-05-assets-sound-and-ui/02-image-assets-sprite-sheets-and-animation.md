# Image Assets, Sprite Sheets, and Animation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how image files become surfaces in a `pygame-ce` game.
- Model animation frames without tying them to keyboard input.
- Use sprite-sheet coordinates as data.
- Test animation timing without opening a game window.

## 🧠 Layman Explanation

Animation in a 2D game is usually a flipbook. The player does not see one magical moving picture. They see one frame, then another, then another, fast enough that the character feels alive.

A sprite sheet is a single image that contains many small frames. Instead of loading twelve separate files, the game can load one sheet and cut out the frames it needs. The beginner trap is to hide that cutting and timing inside the game loop. A cleaner design stores frame coordinates as data and lets a small function decide which frame should be shown.

> Key mental model: animation is timed frame selection, not random drawing.

## 🌍 Why This Matters

Real 2D projects often have many sprites: player idle frames, walking frames, pickups, buttons, effects, and icons. If every sprite loads differently, the project becomes hard to change. If animation timing is deterministic, you can test it and tune it.

| Image Concern | Professional Habit |
|---|---|
| Sprite sheet layout | Store frame rectangles explicitly |
| Frame timing | Use elapsed time or ticks, not guesses |
| Asset fallback | Use placeholder surfaces during prototyping |
| Scaling | Scale once while preparing assets |
| Drawing | Keep rendering separate from rules |

## 📚 Concept Walkthrough

`pygame.Surface` represents an image or drawing target. A loaded image is also a surface. A frame can be described with a rectangle: where the frame begins on the sheet and how large it is.

| Term | Plain Meaning | Practical Use |
|---|---|---|
| Surface | A drawable image area | screen, player image, icon |
| Sprite sheet | One image containing many frames | player walk cycle |
| Frame rectangle | The cutout area for one frame | `(x, y, width, height)` |
| Frame duration | How long a frame stays visible | animation pacing |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
import os
import unittest

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame


@dataclass(frozen=True)
class FrameSpec:
    name: str
    rect: pygame.Rect
    duration_ms: int


def build_placeholder_sheet() -> pygame.Surface:
    sheet = pygame.Surface((96, 32), flags=pygame.SRCALPHA)
    colors = ((80, 160, 220), (105, 190, 130), (240, 190, 75))
    for index, color in enumerate(colors):
        frame = pygame.Rect(index * 32, 0, 32, 32)
        sheet.fill(color, frame)
        pygame.draw.rect(sheet, (20, 24, 32), frame, width=2)
    return sheet


def extract_frames(sheet: pygame.Surface, specs: tuple[FrameSpec, ...]) -> dict[str, pygame.Surface]:
    frames: dict[str, pygame.Surface] = {}
    sheet_bounds = sheet.get_rect()
    for spec in specs:
        if spec.duration_ms <= 0:
            raise ValueError("Frame duration must be positive.")
        if not sheet_bounds.contains(spec.rect):
            raise ValueError(f"Frame {spec.name!r} is outside the sprite sheet.")
        frames[spec.name] = sheet.subsurface(spec.rect).copy()
    return frames


def animation_frame_name(specs: tuple[FrameSpec, ...], elapsed_ms: int) -> str:
    if not specs:
        raise ValueError("Animation needs at least one frame.")
    total_duration = sum(spec.duration_ms for spec in specs)
    position = elapsed_ms % total_duration
    running_total = 0
    for spec in specs:
        running_total += spec.duration_ms
        if position < running_total:
            return spec.name
    return specs[-1].name


def default_walk_specs() -> tuple[FrameSpec, ...]:
    return (
        FrameSpec("walk_1", pygame.Rect(0, 0, 32, 32), 120),
        FrameSpec("walk_2", pygame.Rect(32, 0, 32, 32), 120),
        FrameSpec("walk_3", pygame.Rect(64, 0, 32, 32), 120),
    )


class AnimationTests(unittest.TestCase):
    def test_extract_frames_uses_named_rectangles(self) -> None:
        frames = extract_frames(build_placeholder_sheet(), default_walk_specs())
        self.assertEqual(set(frames), {"walk_1", "walk_2", "walk_3"})
        self.assertEqual(frames["walk_1"].get_size(), (32, 32))

    def test_frame_selection_loops_by_elapsed_time(self) -> None:
        specs = default_walk_specs()
        self.assertEqual(animation_frame_name(specs, 0), "walk_1")
        self.assertEqual(animation_frame_name(specs, 130), "walk_2")
        self.assertEqual(animation_frame_name(specs, 250), "walk_3")
        self.assertEqual(animation_frame_name(specs, 370), "walk_1")

    def test_out_of_bounds_frame_is_rejected(self) -> None:
        bad_specs = (FrameSpec("bad", pygame.Rect(90, 0, 32, 32), 100),)
        with self.assertRaises(ValueError):
            extract_frames(build_placeholder_sheet(), bad_specs)


if __name__ == "__main__":
    unittest.main()
```

The placeholder sheet is generated in memory so the example runs anywhere. In a real project, `build_placeholder_sheet()` would be replaced by a loader that calls `pygame.image.load()` after the asset path is validated.

## ⚠️ Common Mistakes

- Changing animation frames based on CPU speed instead of elapsed time.
- Cutting sprite-sheet rectangles by trial and error without naming them.
- Scaling the same image every frame.
- Letting animation code decide game rules.
- Forgetting to copy a subsurface when a frame should be independent.

## 💡 Reminder

Animation should answer one question: which prepared image should be shown now?

## 🧼 Clean-Code Lens

- Keep frame metadata in data structures.
- Keep elapsed-time calculations small and testable.
- Prepare images once before the main loop.
- Use placeholder art to keep early development unblocked.
- Replace placeholder surfaces with loaded assets behind the same interface.

## 🧪 Practice Tasks

1. Add a fourth frame to the placeholder sheet and update the test.
2. Create a separate idle animation with one slower frame.
3. Write a function that chooses `idle` or `walk` based on movement commands.
4. Add a validation check that frame names are unique.
5. Explain in a README how a future artist should arrange the sheet.

## ✅ Knowledge Check

1. Why is a sprite sheet often easier to manage than many separate frame files?
2. What does `duration_ms` control in the example?
3. Why is elapsed time better than "change every loop"?
4. What does `sheet_bounds.contains(spec.rect)` protect against?
5. Why should animation selection stay separate from game rules?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: fewer files, shared layout, easier loading
END

CHECK 2
BEGIN
  LOOK AT: frame timing, running_total, animation pace
END

CHECK 3
BEGIN
  WATCH: different hardware speed, frame-rate changes, deterministic tests
END

CHECK 4
BEGIN
  CONSIDER: invalid metadata, surface bounds, clear startup failure
END

CHECK 5
BEGIN
  SEPARATE: visual choice, collision rules, scoring rules
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [pygame-ce image documentation](https://pyga.me/docs/ref/image.html)
- [pygame-ce Surface documentation](https://pyga.me/docs/ref/surface.html)
- [pygame-ce Rect documentation](https://pyga.me/docs/ref/rect.html)

## 🧭 Takeaways

- A sprite sheet is a structured image catalog.
- Animation is a deterministic choice based on frame metadata and elapsed time.
- Preparing frames outside the game loop keeps rendering lighter and easier to test.
