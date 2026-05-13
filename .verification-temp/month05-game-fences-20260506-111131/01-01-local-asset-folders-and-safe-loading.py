from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import unittest


ALLOWED_EXTENSIONS = {".png", ".bmp", ".wav", ".ogg", ".ttf"}


@dataclass(frozen=True)
class AssetRequest:
    key: str
    relative_path: str
    required: bool = True


@dataclass(frozen=True)
class AssetPlan:
    root: Path
    requests: tuple[AssetRequest, ...]


def normalize_asset_path(relative_path: str) -> PurePosixPath:
    candidate = PurePosixPath(relative_path)
    if candidate.is_absolute():
        raise ValueError("Asset paths must be relative to the asset folder.")
    if ".." in candidate.parts:
        raise ValueError("Asset paths must not climb outside the asset folder.")
    if candidate.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported asset extension: {candidate.suffix}")
    if len(candidate.parts) < 2:
        raise ValueError("Use a category folder such as images/player.png.")
    return candidate


def validate_asset_plan(plan: AssetPlan) -> dict[str, Path]:
    resolved: dict[str, Path] = {}
    seen_keys: set[str] = set()

    for request in plan.requests:
        if request.key in seen_keys:
            raise ValueError(f"Duplicate asset key: {request.key}")
        seen_keys.add(request.key)

        safe_relative = normalize_asset_path(request.relative_path)
        resolved[request.key] = plan.root.joinpath(*safe_relative.parts)

    return resolved


def build_demo_plan() -> AssetPlan:
    return AssetPlan(
        root=Path("assets"),
        requests=(
            AssetRequest("player", "images/player.png"),
            AssetRequest("coin", "images/coin.png"),
            AssetRequest("click", "audio/click.wav", required=False),
            AssetRequest("hud_font", "fonts/ui.ttf", required=False),
        ),
    )


class AssetPlanTests(unittest.TestCase):
    def test_valid_plan_resolves_under_asset_root(self) -> None:
        resolved = validate_asset_plan(build_demo_plan())
        self.assertEqual(resolved["player"], Path("assets") / "images" / "player.png")

    def test_parent_directory_is_rejected(self) -> None:
        plan = AssetPlan(Path("assets"), (AssetRequest("bad", "../secret.txt"),))
        with self.assertRaises(ValueError):
            validate_asset_plan(plan)

    def test_duplicate_keys_are_rejected(self) -> None:
        plan = AssetPlan(
            Path("assets"),
            (
                AssetRequest("player", "images/player.png"),
                AssetRequest("player", "images/hero.png"),
            ),
        )
        with self.assertRaises(ValueError):
            validate_asset_plan(plan)


if __name__ == "__main__":
    unittest.main()
