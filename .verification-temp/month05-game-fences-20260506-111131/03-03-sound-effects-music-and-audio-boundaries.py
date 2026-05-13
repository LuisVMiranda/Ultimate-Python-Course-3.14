from __future__ import annotations

from dataclasses import dataclass, replace
import unittest


ALLOWED_SOUND_KEYS = {"click", "coin", "blocked", "win", "pause"}


@dataclass(frozen=True)
class SoundEvent:
    key: str
    volume: float = 1.0


@dataclass(frozen=True)
class AudioSettings:
    effects_volume: float = 0.8
    music_volume: float = 0.4
    muted: bool = False


@dataclass(frozen=True)
class PlayResult:
    score: int
    blocked: bool
    won: bool
    sounds: tuple[SoundEvent, ...]


def clamp_volume(value: float) -> float:
    if value < 0.0:
        return 0.0
    if value > 1.0:
        return 1.0
    return value


def validate_sound_event(event: SoundEvent) -> SoundEvent:
    if event.key not in ALLOWED_SOUND_KEYS:
        raise ValueError(f"Unknown sound key: {event.key}")
    return replace(event, volume=clamp_volume(event.volume))


def requested_playback(event: SoundEvent, settings: AudioSettings) -> SoundEvent | None:
    clean_event = validate_sound_event(event)
    if settings.muted or settings.effects_volume == 0:
        return None
    return replace(clean_event, volume=round(clean_event.volume * clamp_volume(settings.effects_volume), 2))


def resolve_move(collected_coin: bool, hit_wall: bool, remaining_coins: int, current_score: int) -> PlayResult:
    sounds: list[SoundEvent] = []
    score = current_score

    if hit_wall:
        sounds.append(SoundEvent("blocked", 0.6))
    if collected_coin:
        score += 10
        sounds.append(SoundEvent("coin", 0.9))

    won = remaining_coins == 0
    if won:
        sounds.append(SoundEvent("win", 1.0))

    return PlayResult(score=score, blocked=hit_wall, won=won, sounds=tuple(sounds))


class AudioBoundaryTests(unittest.TestCase):
    def test_rule_function_returns_sound_events(self) -> None:
        result = resolve_move(collected_coin=True, hit_wall=False, remaining_coins=2, current_score=20)
        self.assertEqual(result.score, 30)
        self.assertEqual(result.sounds, (SoundEvent("coin", 0.9),))

    def test_win_sound_is_requested_when_no_coins_remain(self) -> None:
        result = resolve_move(collected_coin=True, hit_wall=False, remaining_coins=0, current_score=40)
        self.assertEqual([event.key for event in result.sounds], ["coin", "win"])

    def test_muted_settings_skip_playback(self) -> None:
        event = requested_playback(SoundEvent("coin"), AudioSettings(muted=True))
        self.assertIsNone(event)

    def test_volume_is_clamped_and_scaled(self) -> None:
        event = requested_playback(SoundEvent("coin", 2.5), AudioSettings(effects_volume=0.5))
        self.assertEqual(event, SoundEvent("coin", 0.5))

    def test_unknown_sound_key_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            requested_playback(SoundEvent("mystery"), AudioSettings())


if __name__ == "__main__":
    unittest.main()
