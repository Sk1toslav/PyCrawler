import pygame
from entity import Entity


class MessageLog:

    def __init__(self, max_messages: int = 30):
        self.messages: list[tuple[str, tuple[int, int, int]]] = []
        self.max_messages = max_messages

    def add(self, text: str, color: tuple[int, int, int] = (220, 220, 220)):
        self.messages.append((text, color))
        if len(self.messages) > self.max_messages:
            self.messages.pop(0)

    def add_many(self, new_messages: list[tuple[str, tuple[int, int, int]]]):
        for text, color in new_messages:
            self.add(text, color)

    def clear(self):
        self.messages.clear()


def _wrap_text(
    text: str, font: pygame.font.Font, max_width: int
) -> list[str]:
    words = text.split(" ")
    lines: list[str] = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines


def _draw_bar(
    screen: pygame.Surface,
    x: int,
    y: int,
    width: int,
    height: int,
    current_val: int,
    max_val: int,
    fill_color: tuple[int, int, int],
    bg_color: tuple[int, int, int],
    label: str,
    font: pygame.font.Font,
):
    pygame.draw.rect(screen, bg_color, (x, y, width, height), border_radius=4)

    ratio = max(0.0, min(1.0, current_val / max_val)) if max_val > 0 else 0.0
    fill_width = int(width * ratio)
    if fill_width > 0:
        pygame.draw.rect(
            screen, fill_color, (x, y, fill_width, height), border_radius=4
        )

    pygame.draw.rect(screen, (90, 90, 100), (x, y, width, height), width=1, border_radius=4)

    text_surf = font.render(label, True, (245, 245, 245))
    text_rect = text_surf.get_rect(center=(x + width // 2, y + height // 2))
    screen.blit(text_surf, text_rect)


def render_hud(
    screen: pygame.Surface,
    map_width_px: int,
    hud_width_px: int,
    screen_height_px: int,
    player: Entity,
    dungeon_level: int,
    kills: int,
    message_log: MessageLog,
    inspected_text: list[str],
):
    font_title = pygame.font.SysFont("segoeui", 18, bold=True)
    font_regular = pygame.font.SysFont("segoeui", 14)
    font_small = pygame.font.SysFont("segoeui", 13)

    panel_x = map_width_px
    padding = 18
    content_x = panel_x + padding
    content_w = hud_width_px - (padding * 2)

    pygame.draw.rect(
        screen, (20, 20, 26), (panel_x, 0, hud_width_px, screen_height_px)
    )
    pygame.draw.line(
        screen, (70, 70, 85), (panel_x, 0), (panel_x, screen_height_px), 2
    )

    floor_surf = font_title.render(f"Floor: {dungeon_level}", True, (255, 215, 0))
    lvl_surf = font_title.render(f"Level: {player.level}", True, (130, 200, 255))
    screen.blit(floor_surf, (content_x, 14))
    screen.blit(lvl_surf, (content_x + content_w - lvl_surf.get_width(), 14))

    hp_ratio = player.hp / player.max_hp if player.max_hp > 0 else 0
    if hp_ratio > 0.5:
        hp_color = (45, 165, 65)
    elif hp_ratio > 0.25:
        hp_color = (205, 145, 35)
    else:
        hp_color = (195, 45, 45)

    _draw_bar(
        screen=screen,
        x=content_x,
        y=50,
        width=content_w,
        height=24,
        current_val=player.hp,
        max_val=player.max_hp,
        fill_color=hp_color,
        bg_color=(55, 25, 25),
        label=f"HP: {player.hp} / {player.max_hp}",
        font=font_regular,
    )

    _draw_bar(
        screen=screen,
        x=content_x,
        y=82,
        width=content_w,
        height=18,
        current_val=player.xp,
        max_val=player.xp_to_next_level,
        fill_color=(75, 115, 210),
        bg_color=(28, 35, 58),
        label=f"XP: {player.xp} / {player.xp_to_next_level}",
        font=font_small,
    )

    stats_text = f"ATK: {player.attack}   |   DEF: {player.defense}   |   Kills: {kills}"
    stats_surf = font_small.render(stats_text, True, (200, 200, 210))
    screen.blit(stats_surf, (content_x, 112))

    pygame.draw.line(
        screen, (55, 55, 68), (content_x, 142), (content_x + content_w, 142), 1
    )

    inspect_header = font_small.render("INSPECT (mouse hover):", True, (140, 140, 155))
    screen.blit(inspect_header, (content_x, 152))

    pygame.draw.rect(
        screen, (28, 28, 36), (content_x, 174, content_w, 54), border_radius=4
    )
    pygame.draw.rect(
        screen, (55, 55, 68), (content_x, 174, content_w, 54), width=1, border_radius=4
    )

    for idx, line in enumerate(inspected_text[:2]):
        line_color = (235, 235, 240) if idx == 0 else (180, 180, 195)
        line_surf = font_small.render(line, True, line_color)
        screen.blit(line_surf, (content_x + 10, 181 + idx * 20))

    pygame.draw.line(
        screen, (55, 55, 68), (content_x, 242), (content_x + content_w, 242), 1
    )

    log_header = font_small.render("COMBAT LOG:", True, (140, 140, 155))
    screen.blit(log_header, (content_x, 252))

    wrapped_lines: list[tuple[str, tuple[int, int, int]]] = []
    for msg_text, msg_color in message_log.messages:
        for line in _wrap_text(msg_text, font_small, content_w):
            wrapped_lines.append((line, msg_color))

    max_visible_lines = 15
    visible_lines = wrapped_lines[-max_visible_lines:]

    for idx, (line_text, line_color) in enumerate(visible_lines):
        msg_surf = font_small.render(line_text, True, line_color)
        screen.blit(msg_surf, (content_x, 276 + idx * 20))


def render_game_over(
    screen: pygame.Surface,
    screen_width: int,
    screen_height: int,
    death_reason: str,
    dungeon_level: int,
    kills: int,
    player_level: int,
):
    overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 185))
    screen.blit(overlay, (0, 0))

    box_w, box_h = 440, 260
    box_x = (screen_width - box_w) // 2
    box_y = (screen_height - box_h) // 2

    pygame.draw.rect(screen, (25, 22, 28), (box_x, box_y, box_w, box_h), border_radius=8)
    pygame.draw.rect(screen, (190, 50, 50), (box_x, box_y, box_w, box_h), width=2, border_radius=8)

    font_big = pygame.font.SysFont("segoeui", 32, bold=True)
    font_med = pygame.font.SysFont("segoeui", 17)
    font_hint = pygame.font.SysFont("segoeui", 16, bold=True)

    title_surf = font_big.render("YOU DIED", True, (220, 60, 60))
    reason_surf = font_med.render(death_reason, True, (235, 235, 240))
    stats_surf = font_med.render(
        f"Floor: {dungeon_level}   |   Level: {player_level}   |   Kills: {kills}",
        True,
        (190, 190, 205),
    )
    restart_surf = font_hint.render(
        "Press [R] to restart   |   [ESC] to quit",
        True,
        (255, 215, 0),
    )

    center_x = screen_width // 2
    screen.blit(title_surf, title_surf.get_rect(center=(center_x, box_y + 52)))
    screen.blit(reason_surf, reason_surf.get_rect(center=(center_x, box_y + 108)))
    screen.blit(stats_surf, stats_surf.get_rect(center=(center_x, box_y + 150)))
    screen.blit(restart_surf, restart_surf.get_rect(center=(center_x, box_y + 208)))