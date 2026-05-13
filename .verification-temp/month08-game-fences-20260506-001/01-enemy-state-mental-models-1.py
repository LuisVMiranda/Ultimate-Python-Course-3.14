from dataclasses import dataclass
from enum import Enum, auto


class EnemyState(Enum):
    PATROL = auto()
    CHASE = auto()
    FLEE = auto()
    STUNNED = auto()


@dataclass(frozen=True)
class EnemySignals:
    distance_to_player: int
    can_see_player: bool
    health: int
    stun_ticks_left: int = 0


def choose_enemy_state(signals: EnemySignals) -> EnemyState:
    if signals.stun_ticks_left > 0:
        return EnemyState.STUNNED
    if signals.health <= 2:
        return EnemyState.FLEE
    if signals.can_see_player and signals.distance_to_player <= 5:
        return EnemyState.CHASE
    return EnemyState.PATROL


def describe_state(state: EnemyState) -> str:
    descriptions = {
        EnemyState.PATROL: "following a safe route",
        EnemyState.CHASE: "pressuring the player",
        EnemyState.FLEE: "creating distance to recover",
        EnemyState.STUNNED: "waiting before acting again",
    }
    return descriptions[state]


examples = [
    EnemySignals(distance_to_player=8, can_see_player=True, health=5),
    EnemySignals(distance_to_player=3, can_see_player=True, health=5),
    EnemySignals(distance_to_player=3, can_see_player=True, health=1),
]

for signals in examples:
    state = choose_enemy_state(signals)
    print(f"{state.name}: {describe_state(state)}")