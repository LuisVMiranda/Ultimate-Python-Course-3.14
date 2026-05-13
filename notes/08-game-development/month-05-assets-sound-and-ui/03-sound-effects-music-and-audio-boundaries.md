# Sound Effects, Music, and Audio Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between sound events and sound playback.
- Model audio feedback without requiring an audio device during tests.
- Validate volume and sound keys before playback.
- Keep music and effects from taking over gameplay code.

## 🧠 Layman Explanation

Sound is feedback. A coin sound tells the player, "That action worked." A menu click says, "Your input was accepted." Music sets the mood. But sound should not be the reason your game rules become impossible to test.

Instead of playing audio directly from every rule function, the rule function can return a sound event such as `coin` or `error`. A separate audio layer decides whether that event maps to a real `pygame.mixer.Sound`, a muted setting, or a test log.

> Key mental model: game rules request sounds; the audio system plays them.

## 🌍 Why This Matters

Many machines that run automated tests have no audio device. Some players mute music but keep effects. Some packaged builds are missing a sound file. A clean audio boundary makes all of those situations manageable.

| Audio Concern | Clean Design |
|---|---|
| Sound effect | Short event such as click, coin, hit |
| Music | Longer track controlled by screen or level state |
| Volume | Validated user setting |
| Missing audio device | Graceful mute or no-op playback |
| Tests | Inspect requested events, not speaker output |

## 📚 Concept Walkthrough

The example below models sound as data. A `SoundEvent` says what should happen and how loud it should be. Tests can verify that collecting a coin requests the `coin` sound without playing anything.

| Term | Plain Meaning | Practical Use |
|---|---|---|
| Sound event | A request to play feedback | `coin`, `click`, `blocked` |
| Playback layer | Code that talks to `pygame.mixer` | actual speaker output |
| Volume clamp | Keeps volume in a safe range | `0.0` through `1.0` |
| Muted mode | Records no playback | tests and accessibility |

## 💻 Code Example

```python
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
```

A later playback layer can load `pygame.mixer.Sound` objects and call `.play()` for validated events. The gameplay tests do not need to prove that speakers work; they need to prove the game requests the right feedback at the right time.

## ⚠️ Common Mistakes

- Calling `pygame.mixer.Sound(...).play()` directly inside scoring rules.
- Failing tests because the machine has no audio output.
- Letting user settings create negative or too-loud volume values.
- Reusing the same sound key for unrelated feedback.
- Playing music every frame instead of only when the screen or level changes.

## 💡 Reminder

Sound is player feedback, but playback is an I/O boundary.

## 🧼 Clean-Code Lens

- Return sound events from rules.
- Validate sound keys against a known list.
- Keep volume values between `0.0` and `1.0`.
- Keep mute and volume settings outside scoring logic.
- Let tests inspect sound-event intent instead of real audio output.

## 🧪 Practice Tasks

1. Add a `hazard` sound key and test when it should be requested.
2. Add separate `music_enabled` and `effects_enabled` settings.
3. Write pseudocode for a `PygameAudioPlayer` that loads sounds once.
4. Add a test that a wall hit and coin collection can request two events.
5. Explain why background music should be controlled by screen state.

## ✅ Knowledge Check

1. Why does the example return `SoundEvent` objects instead of playing audio directly?
2. What does `requested_playback()` do when the game is muted?
3. Why should unknown sound keys raise an error?
4. What range should volume values stay within?
5. Which layer should use `pygame.mixer.Sound` in a larger project?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: testability, audio device independence, separation of concerns
END

CHECK 2
BEGIN
  LOOK AT: muted setting, None result, no playback
END

CHECK 3
BEGIN
  WATCH: typos, missing assets, clear startup feedback
END

CHECK 4
BEGIN
  REMEMBER: minimum 0.0, maximum 1.0
END

CHECK 5
BEGIN
  USE: audio boundary, prepared assets, pygame mixer adapter
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [pygame-ce mixer documentation](https://pyga.me/docs/ref/mixer.html)
- [pygame-ce music documentation](https://pyga.me/docs/ref/music.html)

## 🧭 Takeaways

- Rules should request audio feedback, not control speakers directly.
- Muting, volume, and missing devices are easier when audio has a boundary.
- Sound events are simple to test and easy to connect to `pygame-ce` later.
