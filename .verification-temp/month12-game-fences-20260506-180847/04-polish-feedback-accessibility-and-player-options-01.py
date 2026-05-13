from dataclasses import dataclass


VALID_DIFFICULTIES = {"relaxed", "normal", "challenge"}


@dataclass(frozen=True)
class PlayerOptions:
    difficulty: str = "normal"
    high_contrast: bool = False
    reduced_motion: bool = False
    show_debug: bool = False


def validate_options(options: PlayerOptions) -> list[str]:
    issues: list[str] = []
    if options.difficulty not in VALID_DIFFICULTIES:
        issues.append(f"unsupported difficulty: {options.difficulty}")
    return issues


def hazard_speed_for(options: PlayerOptions) -> int:
    speeds = {"relaxed": 1, "normal": 2, "challenge": 3}
    return speeds[options.difficulty]


def palette_for(options: PlayerOptions) -> dict[str, str]:
    if options.high_contrast:
        return {"background": "black", "player": "white", "star": "yellow", "hazard": "red"}
    return {"background": "navy", "player": "sky", "star": "gold", "hazard": "tomato"}


def describe_feedback(options: PlayerOptions) -> list[str]:
    feedback = ["show score", "show health", "show restart hint"]
    if not options.reduced_motion:
        feedback.append("brief collection pulse")
    if options.show_debug:
        feedback.append("show hit boxes during development")
    return feedback


def main() -> None:
    options = PlayerOptions(difficulty="relaxed", high_contrast=True, reduced_motion=True)
    issues = validate_options(options)
    if issues:
        raise SystemExit(issues)
    print({"speed": hazard_speed_for(options), "palette": palette_for(options)})
    print(describe_feedback(options))


if __name__ == "__main__":
    main()