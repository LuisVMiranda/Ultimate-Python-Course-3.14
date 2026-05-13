import cProfile
import io
import pstats
from dataclasses import dataclass
from pstats import SortKey


@dataclass(frozen=True)
class Actor:
    x: int
    y: int
    team: str


def distance_squared(left: Actor, right: Actor) -> int:
    return (left.x - right.x) ** 2 + (left.y - right.y) ** 2


def count_nearby_enemies(actors: list[Actor], radius: int) -> int:
    radius_squared = radius * radius
    total = 0
    for actor in actors:
        if actor.team != "enemy":
            continue
        for other in actors:
            if other.team == "player" and distance_squared(actor, other) <= radius_squared:
                total += 1
    return total


def build_scene(enemy_count: int = 200) -> list[Actor]:
    actors = [Actor(10, 10, "player")]
    for index in range(enemy_count):
        actors.append(Actor(index % 40, index // 40, "enemy"))
    return actors


def profile_workload() -> str:
    actors = build_scene()
    profiler = cProfile.Profile()
    profiler.enable()
    result = count_nearby_enemies(actors, radius=8)
    profiler.disable()

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)
    stats.strip_dirs().sort_stats(SortKey.CUMULATIVE).print_stats(6)
    return f"nearby enemies: {result}\n{stream.getvalue()}"


if __name__ == "__main__":
    print(profile_workload())
