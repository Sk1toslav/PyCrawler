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

    @property
    def is_alive(self) -> bool:
        return self.hp > 0

    def move(self, dx: int, dy: int):
        self.x += dx
        self.y += dy

    def take_damage(self, amount: int):
        self.hp = max(0, self.hp - amount)

    def attack_target(self, target: "Entity"):
        damage = max(0, self.attack - target.defense)
        target.take_damage(damage)

        if damage > 0:
            print(f"{self.name} útočí na {target.name} za {damage} HP! ({target.name}: {target.hp}/{target.max_hp} HP)")
        else:
            print(f"{self.name} útočí na {target.name}, ale neprojde přes obranu!")

        if not target.is_alive:
            print(f"-> {target.name} byl poražen!")

    def render(self, screen: pygame.Surface, tile_size: int):
        rect = pygame.Rect(
            self.x * tile_size,
            self.y * tile_size,
            tile_size,
            tile_size,
        )
        pygame.draw.rect(screen, self.color, rect)