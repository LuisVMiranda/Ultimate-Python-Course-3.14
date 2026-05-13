from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Box:
    left: int
    top: int
    width: int
    height: int

    @property
    def right(self) -> int:
        return self.left + self.width

    @property
    def bottom(self) -> int:
        return self.top + self.height


@dataclass(frozen=True)
class PlayerStatus:
    health: int
    invulnerable_ticks: int = 0


@dataclass(frozen=True)
class ContactResult:
    player: PlayerStatus
    message: str | None


def overlaps(left: Box, right: Box) -> bool:
    return (
        left.left < right.right
        and left.right > right.left
        and left.top < right.bottom
        and left.bottom > right.top
    )


def tick_invulnerability(player: PlayerStatus) -> PlayerStatus:
    return replace(player, invulnerable_ticks=max(0, player.invulnerable_ticks - 1))


def apply_enemy_contact(player: PlayerStatus, player_box: Box, enemy_box: Box) -> ContactResult:
    if not overlaps(player_box, enemy_box):
        return ContactResult(player=tick_invulnerability(player), message=None)
    if player.invulnerable_ticks > 0:
        return ContactResult(player=tick_invulnerability(player), message="Enemy contact blocked by recovery time.")
    damaged = PlayerStatus(health=max(0, player.health - 1), invulnerable_ticks=30)
    return ContactResult(player=damaged, message="Enemy hit! Recovery time started.")


player_box = Box(left=10, top=10, width=20, height=20)
enemy_box = Box(left=25, top=10, width=20, height=20)
status = PlayerStatus(health=3)

first = apply_enemy_contact(status, player_box, enemy_box)
second = apply_enemy_contact(first.player, player_box, enemy_box)

print(first.player, first.message)
print(second.player, second.message)