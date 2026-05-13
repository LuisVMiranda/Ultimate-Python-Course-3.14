from dataclasses import dataclass


@dataclass(frozen=True)
class GameScope:
    title: str
    player_action: str
    challenge: str
    win_condition: str
    loss_condition: str
    proof: tuple[str, ...]


def validate_scope(scope: GameScope) -> list[str]:
    issues: list[str] = []
    required_text = {
        "title": scope.title,
        "player_action": scope.player_action,
        "challenge": scope.challenge,
        "win_condition": scope.win_condition,
        "loss_condition": scope.loss_condition,
    }
    for label, value in required_text.items():
        if not value.strip():
            issues.append(f"{label} must be clear")
    if len(scope.proof) < 3:
        issues.append("proof should include at least tests, run instructions, and README notes")
    return issues


def describe_scope(scope: GameScope) -> str:
    return (
        f"{scope.title}: player will {scope.player_action}; "
        f"challenge is {scope.challenge}; win by {scope.win_condition}; "
        f"lose by {scope.loss_condition}."
    )


def main() -> None:
    scope = GameScope(
        title="Star Orchard",
        player_action="move, collect stars, and avoid a hazard",
        challenge="one predictable patrolling hazard",
        win_condition="collecting every star",
        loss_condition="running out of health",
        proof=("unit tests", "smoke command", "portfolio README", "release checklist"),
    )
    issues = validate_scope(scope)
    if issues:
        raise SystemExit(issues)
    print(describe_scope(scope))


if __name__ == "__main__":
    main()