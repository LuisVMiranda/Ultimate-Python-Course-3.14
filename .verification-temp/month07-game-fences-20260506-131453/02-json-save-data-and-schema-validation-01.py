import json
from dataclasses import dataclass, asdict


CURRENT_SCHEMA_VERSION = 1


@dataclass(frozen=True)
class GameProfile:
    schema_version: int
    player_name: str
    highest_level_unlocked: int
    best_score: int
    muted: bool


def default_profile() -> GameProfile:
    return GameProfile(CURRENT_SCHEMA_VERSION, "Player", 1, 0, False)


def profile_to_json(profile: GameProfile) -> str:
    return json.dumps(asdict(profile), indent=2, sort_keys=True)


def require_int(data: dict[str, object], key: str, minimum: int, maximum: int) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{key} must be an integer.")
    if value < minimum or value > maximum:
        raise ValueError(f"{key} is outside the allowed range.")
    return value


def load_profile_from_text(text: str) -> GameProfile:
    raw = json.loads(text)
    if not isinstance(raw, dict):
        raise ValueError("Profile save must be a JSON object.")

    schema_version = require_int(raw, "schema_version", 1, CURRENT_SCHEMA_VERSION)
    player_name = raw.get("player_name")
    muted = raw.get("muted")

    if not isinstance(player_name, str) or not player_name.strip():
        raise ValueError("player_name must be non-empty text.")
    if len(player_name) > 24:
        raise ValueError("player_name is too long for the profile screen.")
    if not isinstance(muted, bool):
        raise ValueError("muted must be true or false.")

    return GameProfile(
        schema_version=schema_version,
        player_name=player_name.strip(),
        highest_level_unlocked=require_int(raw, "highest_level_unlocked", 1, 12),
        best_score=require_int(raw, "best_score", 0, 999_999),
        muted=muted,
    )


if __name__ == "__main__":
    saved_text = profile_to_json(default_profile())
    print(saved_text)
    print(load_profile_from_text(saved_text))
