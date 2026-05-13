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
