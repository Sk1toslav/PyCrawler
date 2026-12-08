import pygame


class Entity:

    def __init__(
        self,
        x: int,
        y: int,
        name: str,
        color: tuple[int, int, int],
        max_hp: int,
        attack: int,
        defense: int,
        blocks_movement: bool = True,
        xp: int = 0,
        level: int = 1,
    ):
        self.x = x
        self.y = y
        self.name = name
        self.color = color
        self.max_hp = max_hp
        self.hp = max_hp
        self.attack = attack
        self.defense = defense
        self.blocks_movement = blocks_movement
        self.xp = xp
        self.level = level

    @property
    def is_alive(self) -> bool:
        return self.hp > 0

    @property
    def xp_to_next_level(self) -> int:
        return self.level * 30

    def move(self, dx: int, dy: int):
        self.x += dx
        self.y += dy

    def take_damage(self, amount: int):
        self.hp = max(0, self.hp - amount)

    def heal(self, amount: int) -> int:
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old_hp

    def gain_xp(self, amount: int) -> list[tuple[str, tuple[int, int, int]]]:
        messages: list[tuple[str, tuple[int, int, int]]] = []
        self.xp += amount

        while self.xp >= self.xp_to_next_level:
            self.xp -= self.xp_to_next_level
            self.level += 1
            self.max_hp += 5
            self.hp = self.max_hp
            self.attack += 1

            stat_bonus = "+5 HP, +1 ATK"
            if self.level % 2 == 0:
                self.defense += 1
                stat_bonus += ", +1 DEF"

            messages.append(
                (f"LEVEL UP! Level {self.level} ({stat_bonus})", (255, 215, 0))
            )

        return messages

    def attack_target(self, target: "Entity") -> list[tuple[str, tuple[int, int, int]]]:
        messages: list[tuple[str, tuple[int, int, int]]] = []
        damage = max(0, self.attack - target.defense)
        target.take_damage(damage)

        hit_color = (230, 230, 230) if self.name == "Player" else (235, 85, 85)

        if damage > 0:
            messages.append(
                (f"{self.name} -> {target.name}: -{damage} HP", hit_color)
            )
        else:
            messages.append(
                (f"{self.name} hits {target.name}, but deals no damage!", (150, 150, 150))
            )

        if not target.is_alive:
            messages.append(
                (f"{target.name} defeated! (+{target.xp} XP)", (255, 185, 70))
            )
            if target.xp > 0:
                messages.extend(self.gain_xp(target.xp))

        return messages

    def render(self, screen: pygame.Surface, tile_size: int):
        rect = pygame.Rect(
            self.x * tile_size,
            self.y * tile_size,
            tile_size,
            tile_size,
        )
        pygame.draw.rect(screen, self.color, rect)