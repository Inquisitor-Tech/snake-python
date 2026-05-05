"""
main.py
-------
Retro Arcade Collection — Main Menu
------------------------------------
Run this file to start the arcade.

    python main.py

Use UP / DOWN arrows to pick a game, ENTER to launch it.
"""

import sys
import pygame
from constants import *
import snake
import pong
import breakout
from sound_manager import init_sounds, play_sound
from high_scores import init_high_scores, get_all_high_scores

# ── Menu options ──────────────────────────────────────────────────────────────
GAMES = [
    ("🐍  Snake",    snake.run),
    ("🏓  Pong",     pong.run),
    ("🧱  Breakout", breakout.run),
]


def draw_menu(screen, font, big_font, small_font, selected):
    """Render the main menu screen."""
    screen.fill(GREY)

    # Draw subtle grid
    for c in range(0, WINDOW_WIDTH, CELL_SIZE):
        pygame.draw.line(screen, DARK_GREY, (c, 0), (c, WINDOW_HEIGHT))
    for r in range(0, WINDOW_HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, DARK_GREY, (0, r), (WINDOW_WIDTH, r))

    # Title
    title = big_font.render("RETRO ARCADE", True, GREEN)
    screen.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 140)))

    subtitle = small_font.render("SELECT A GAME", True, DARK_GREY)
    screen.blit(subtitle, subtitle.get_rect(center=(WINDOW_WIDTH // 2, 195)))

    # Horizontal rule
    pygame.draw.line(screen, DARK_GREY,
                     (80, 215), (WINDOW_WIDTH - 80, 215), 1)

    # Get high scores
    high_scores = get_all_high_scores()

    # Game options with high scores
    for i, (name, _) in enumerate(GAMES):
        y = 270 + i * 80
        is_selected = i == selected

        if is_selected:
            # Highlight box
            box = pygame.Rect(80, y - 18, WINDOW_WIDTH - 160, 52)
            pygame.draw.rect(screen, DARK_GREY, box, border_radius=6)
            pygame.draw.rect(screen, GREEN, box, 2, border_radius=6)

        colour = WHITE if is_selected else WHITE_DIM
        label  = font.render(name, True, colour)
        screen.blit(label, label.get_rect(center=(WINDOW_WIDTH // 2, y + 8)))
        
        # High score display
        game_key = name.lower().split()[1]  # Extract "snake", "pong", "breakout"
        if game_key in high_scores:
            hs_text = f"High: {high_scores[game_key]}"
            hs_label = small_font.render(hs_text, True, DARK_GREY)
            screen.blit(hs_label, hs_label.get_rect(center=(WINDOW_WIDTH // 2, y + 25)))

    # Footer
    footer = small_font.render("↑ ↓ to select   ENTER to play   ESC to quit", True, DARK_GREY)
    screen.blit(footer, footer.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 30)))


def main():
    pygame.init()
    init_sounds()  # Initialize sound system
    init_high_scores()  # Initialize high score system
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Retro Arcade")
    clock = pygame.time.Clock()

    font      = pygame.font.SysFont(FONT_NAME, 30, bold=True)
    big_font  = pygame.font.SysFont(FONT_NAME, 58, bold=True)
    small_font = pygame.font.SysFont(FONT_NAME, 16)

    selected = 0

    while True:
        clock.tick(FPS)

        # ── Events ────────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(GAMES)
                    play_sound('menu_move')
                if event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(GAMES)
                    play_sound('menu_move')
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    # Launch the selected game
                    play_sound('menu_select')
                    _, game_fn = GAMES[selected]
                    result = game_fn(screen, clock)
                    if result == "quit":
                        pygame.quit()
                        sys.exit()
                    # Otherwise loop back to menu

        # ── Draw ──────────────────────────────────────────────────────────────
        draw_menu(screen, font, big_font, small_font, selected)
        pygame.display.flip()


if __name__ == "__main__":
    main()
