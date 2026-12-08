import sys
import pygame
from procgen import generate_dungeon
from fov import compute_fov
from entity import Entity


SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TILE_SIZE = 32

GRID_WIDTH = SCREEN_WIDTH // TILE_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // TILE_SIZE

COLOR_BG = (10, 10, 10)
COLOR_GRID = (30, 30, 30)
COLOR_WALL_VISIBLE = (120, 120, 120)
COLOR_WALL_EXPLORED = (50, 50, 55)
COLOR_FLOOR_VISIBLE = (35, 35, 40)
COLOR_FLOOR_EXPLORED = (20, 20, 23)
COLOR_PLAYER = (50, 205, 50)
COLOR_STAIRS = (255, 215, 0)


def get_blocking_entity_at(
    entities: list[Entity], target_x: int, target_y: int
) -> Entity | None:
    """Vrátí živou entitu na zadaných souřadnicích, nebo None."""
    for entity in entities:
        if (
            entity.blocks_movement
            and entity.is_alive
            and entity.x == target_x
            and entity.y == target_y
        ):
            return entity
    return None

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("PyCrawler")
    clock = pygame.time.Clock()

    game_map, player_start, stairs_pos, enemies = generate_dungeon(
        max_rooms=10,
        room_min_size=4,
        room_max_size=8,
        map_width=GRID_WIDTH,
        map_height=GRID_HEIGHT,
    )

    player = Entity(
        x=player_start[0],
        y=player_start[1],
        name="Hráč",
        color=COLOR_PLAYER,
        max_hp=20,
        attack=5,
        defense=1,
    )

    explored_tiles: set[tuple[int, int]] = set()
    visible_tiles = compute_fov(game_map, player.x, player.y)
    explored_tiles.update(visible_tiles)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN and player.is_alive:
                dx, dy = 0, 0
                if event.key in (pygame.K_w, pygame.K_UP):
                    dy = -1
                elif event.key in (pygame.K_a, pygame.K_LEFT):
                    dx = -1
                elif event.key in (pygame.K_s, pygame.K_DOWN):
                    dy = 1
                elif event.key in (pygame.K_d, pygame.K_RIGHT):
                    dx = 1

                if dx != 0 or dy != 0:
                    dest_x = player.x + dx
                    dest_y = player.y + dy
                    player_acted = False

                    if (
                        0 <= dest_y < len(game_map)
                        and 0 <= dest_x < len(game_map[0])
                        and game_map[dest_y][dest_x] != 1
                    ):
                        target = get_blocking_entity_at(enemies, dest_x, dest_y)
                        if target:
                            player.attack_target(target)
                            player_acted = True
                        else:
                            player.move(dx, dy)
                            player_acted = True

                    if player_acted:
                        enemies = [e for e in enemies if e.is_alive]

                        if (player.x, player.y) == stairs_pos:
                            player.hp = min(player.max_hp, player.hp + 6)
                            game_map, player_start, stairs_pos, enemies = generate_dungeon(
                                max_rooms=10,
                                room_min_size=4,
                                room_max_size=8,
                                map_width=GRID_WIDTH,
                                map_height=GRID_HEIGHT,
                            )
                            player.x, player.y = player_start
                            explored_tiles = set()

                        visible_tiles = compute_fov(game_map, player.x, player.y)
                        explored_tiles.update(visible_tiles)

                        for enemy in enemies:
                            if not player.is_alive:
                                break

                            dist_sq = (player.x - enemy.x) ** 2 + (player.y - enemy.y) ** 2
                            if (enemy.x, enemy.y) in visible_tiles and dist_sq <= 4 ** 2:
                                dx_e = player.x - enemy.x
                                dy_e = player.y - enemy.y

                                if abs(dx_e) + abs(dy_e) == 1:
                                    enemy.attack_target(player)
                                else:
                                    step_x = 1 if dx_e > 0 else (-1 if dx_e < 0 else 0)
                                    step_y = 1 if dy_e > 0 else (-1 if dy_e < 0 else 0)

                                    moves = (
                                        [(step_x, 0), (0, step_y)]
                                        if abs(dx_e) >= abs(dy_e)
                                        else [(0, step_y), (step_x, 0)]
                                    )

                                    for mx, my in moves:
                                        if mx == 0 and my == 0:
                                            continue
                                        new_ex = enemy.x + mx
                                        new_ey = enemy.y + my

                                        if (
                                            0 <= new_ey < len(game_map)
                                            and 0 <= new_ex < len(game_map[0])
                                            and game_map[new_ey][new_ex] != 1
                                            and (new_ex, new_ey) != (player.x, player.y)
                                            and get_blocking_entity_at(enemies, new_ex, new_ey) is None
                                        ):
                                            enemy.move(mx, my)
                                            break

        screen.fill(COLOR_BG)

        for row_idx, row in enumerate(game_map):
            for col_idx, tile in enumerate(row):
                pos = (col_idx, row_idx)

                if pos in visible_tiles:
                    color = COLOR_WALL_VISIBLE if tile == 1 else COLOR_FLOOR_VISIBLE
                elif pos in explored_tiles:
                    color = COLOR_WALL_EXPLORED if tile == 1 else COLOR_FLOOR_EXPLORED
                else:
                    continue

                tile_rect = pygame.Rect(
                    col_idx * TILE_SIZE,
                    row_idx * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE,
                )
                pygame.draw.rect(screen, color, tile_rect)

        if stairs_pos in explored_tiles:
            stairs_rect = pygame.Rect(
                stairs_pos[0] * TILE_SIZE,
                stairs_pos[1] * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE,
            )
            pygame.draw.rect(screen, COLOR_STAIRS, stairs_rect)

        for enemy in enemies:
            if (enemy.x, enemy.y) in visible_tiles:
                enemy.render(screen, TILE_SIZE)

        for x in range(0, SCREEN_WIDTH, TILE_SIZE):
            pygame.draw.line(screen, COLOR_GRID, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, TILE_SIZE):
            pygame.draw.line(screen, COLOR_GRID, (0, y), (SCREEN_WIDTH, y))

        player.render(screen, TILE_SIZE)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()