# Portfolio Game Scope And Finish Criteria

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define a small game that can actually be finished.
- Separate must-have features from tempting extras.
- Write finish criteria that a teammate or reviewer can verify.
- Connect game scope to portfolio value.

## 🧠 Layman Explanation

A portfolio game is like a short film. A clean three-minute film with a beginning, middle, and ending is stronger than a half-built movie with twenty scenes and no ending. Your goal is not to prove that you can imagine a huge game. Your goal is to prove that you can finish a playable slice with discipline.

> Key mental model: a finished tiny game teaches employers more than a huge unfinished plan.

## 🌍 Why This Matters

Game projects fail when scope grows faster than the developer's ability to test and polish. Real studios fight the same problem with milestones, vertical slices, release checklists, and feature cuts. A beginner can practice those professional habits with a game small enough to understand.

| Scope choice | Weak portfolio signal | Strong portfolio signal |
|---|---|---|
| "Open-world RPG" | Too large to finish alone | Not credible for a beginner capstone |
| "Platformer engine" | May hide missing gameplay | Needs many systems before it feels complete |
| "Collect stars while avoiding one hazard" | Small but playable | Easy to finish, test, and explain |
| "Five menus before gameplay" | Time spent away from core loop | Useful only after the game is fun |

## 📚 Concept Walkthrough

A good capstone scope has four boundaries:

| Boundary | Question | Example |
|---|---|---|
| Player action | What does the player do every few seconds? | Move and collect stars. |
| Challenge | What pushes back? | A patrolling hazard. |
| Goal | How does the game end? | Collect enough stars before health runs out. |
| Proof | How do you show it works? | Tests, smoke run, screenshots, and README. |

For this month, the game is **Star Orchard**:

- The player moves on a simple 2D field.
- Stars appear at fixed positions.
- A hazard patrols horizontally.
- Collecting all stars wins.
- Taking too many hits loses.
- The game writes a local, privacy-aware run report.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Starting with art, menus, or lore before the core loop works.
- Adding random enemies before the deterministic rules are testable.
- Calling the game finished without a win state, loss state, and restart path.
- Depending on private local files that a reviewer cannot recreate.
- Writing a README that describes dreams instead of the actual playable build.

## 💡 Reminder

Your capstone scope should be boring enough to finish and polished enough to respect the player's time.

## 🧼 Clean-Code Lens

- Write the scope in plain language before code.
- Keep every feature tied to a player-facing reason.
- Choose deterministic rules before adding randomness.
- Treat finish criteria as checks, not opinions.
- Cut features that do not strengthen the core loop.

## 🧪 Practice Tasks

1. Write a one-paragraph scope for a two-minute arcade game.
2. List three features you will intentionally exclude.
3. Write one win condition and one loss condition.
4. Add four proof items that a reviewer could verify.

## ✅ Knowledge Check

1. Why is a finished tiny game often stronger than a large unfinished game?
2. What four boundaries keep a capstone scope under control?
3. Why should the first enemy behavior be predictable?
4. What proof items belong beside a portfolio game?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: completion, polish, credibility, reviewer time
END

CHECK 2
BEGIN
  CONSIDER: player action, challenge, goal, proof
END

CHECK 3
BEGIN
  CONSIDER: deterministic tests, beginner debugging, fair gameplay
END

CHECK 4
BEGIN
  CONSIDER: tests, smoke run, README, release notes, screenshot plan
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pygame-ce documentation: Tutorials](https://pyga.me/docs/)
- [Game accessibility guidelines: Basic guidelines](https://gameaccessibilityguidelines.com/basic/)

## 🧭 Takeaways

- Scope is an engineering decision, not only a creative decision.
- A portfolio game needs clear finish criteria.
- Small deterministic mechanics are easier to test, tune, and explain.
