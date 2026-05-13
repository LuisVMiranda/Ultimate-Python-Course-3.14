from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class RunState:
    level_id: str
    score_this_run: int
    player_x: int
    player_y: int


@dataclass(frozen=True)
class ProfileState:
    player_name: str
    highest_level_unlocked: int
    best_score: int
    muted: bool


def finish_run(profile: ProfileState, run: RunState) -> ProfileState:
    unlocked = max(profile.highest_level_unlocked, int(run.level_id.removeprefix("level-")))
    best_score = max(profile.best_score, run.score_this_run)
    return ProfileState(
        player_name=profile.player_name,
        highest_level_unlocked=unlocked,
        best_score=best_score,
        muted=profile.muted,
    )


def profile_to_save_data(profile: ProfileState) -> dict[str, object]:
    return asdict(profile)


if __name__ == "__main__":
    current_profile = ProfileState("Player", 1, 1200, False)
    completed_run = RunState("level-2", 1800, 7, 4)
    updated = finish_run(current_profile, completed_run)
    print(profile_to_save_data(updated))
