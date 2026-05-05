"""
pong.py
-------
Two-player Pong module for the Retro Arcade Collection.

Player 1 (left):  W / S keys
Player 2 (right): UP / DOWN arrow keys
"""

import pygame
from constants import *

PADDLE_W      = 12
PADDLE_H      = 80
PADDLE_SPEED  = 5
BALL_SIZE      = 12
BALL_SPEED_X   = 4
BALL_SPEED_Y   = 4
WINNING_SCORE  = 7


class Paddle:
    def __init__(self, x):
        self.rect = pygame.Rect(x, WINDOW_HEIGHT // 2 - PADDLE_H // 2,
                                PADDLE_W, PADDLE_H)
        self.score = 0

    def move(self, up_key, down_key, keys):
        if keys[up_key]   and self.rect.top    > 0:
            self.rect.y -= PADDLE_SPEED
        if keys[down_key] and self.rect.bottom < WINDOW_HEIGHT:
            self.rect.y += PADDLE_SPEED

    def draw(self, surface):
        pygame.draw.rect(surface, WHITE_DIM, self.rect, border_radius=4)


class Ball:
    def __init__(self):
        self.reset()

    def reset(self):
        self.rect = pygame.Rect(
            WINDOW_WIDTH  // 2 - BALL_SIZE // 2,
            WINDOW_HEIGHT // 2 - BALL_SIZE // 2,
            BALL_SIZE, BALL_SIZE
        )
        # Alternate serve direction each reset
        self.vx = BALL_SPEED_X
        self.vy = BALL_SPEED_Y

    def update(self, p1, p2):
        """Move ball, bounce off walls and paddles. Returns 0, 1, or 2 (scorer)."""
        self.rect.x += self.vx
        self.rect.y += self.vy

        # Top / bottom wall bounce
        if self.rect.top <= 0 or self.rect.bottom >= WINDOW_HEIGHT:
            self.vy *= -1

        # Paddle collisions
        if self.rect.colliderect(p1.rect) and self.vx < 0:
            self.rect.left = p1.rect.right
            self.vx *= -1
            # Angle based on where ball hits paddle
            offset = (self.rect.centery - p1.rect.centery) / (PADDLE_H / 2)
            self.vy = int(offset * BALL_SPEED_Y * 2)

        if self.rect.colliderect(p2.rect) and self.vx > 0:
            self.rect.right = p2.rect.left
            self.vx *= -1
            offset = (self.rect.centery - p2.rect.centery) / (PADDLE_H / 2)
            self.vy = int(offset * BALL_SPEED_Y * 2)

        # Prevent ball getting stuck horizontal
        if self.vy == 0:
            self.vy = 2

        # Out of bounds — return who scored
        if self.rect.right < 0:
            return 2   # P2 scores
        if self.rect.left > WINDOW_WIDTH:
            return 1   # P1 scores

        return 0   # No score

    def draw(self, surface):
        pygame.draw.rect(surface, RED, self.rect, border_radius=3)


def draw_court(surface):
    """Draw the centre line and grid background."""
    for r in range(0, WINDOW_HEIGHT, CELL_SIZE):
        pygame.draw.rect(surface, DARK_GREY,
                         pygame.Rect(0, r, WINDOW_WIDTH, CELL_SIZE), 1)
    # Dashed centre line
    for y in range(0, WINDOW_HEIGHT, 20):
        pygame.draw.rect(surface, DARK_GREY, pygame.Rect(WINDOW_WIDTH // 2 - 1, y, 2, 10))


def draw_scores(surface, font, p1, p2):
    s1 = font.render(str(p1.score), True, WHITE)
    s2 = font.render(str(p2.score), True, WHITE)
    surface.blit(s1, s1.get_rect(center=(WINDOW_WIDTH // 4,     50)))
    surface.blit(s2, s2.get_rect(center=(WINDOW_WIDTH * 3 // 4, 50)))


def draw_overlay(surface, font, big_font, message, sub):
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    surface.blit(overlay, (0, 0))
    title = big_font.render(message, True, GREEN)
    surface.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 40)))
    hint = font.render(sub, True, WHITE_DIM)
    surface.blit(hint, hint.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30)))


def run(screen, clock):
    """Run the Pong game. Returns 'menu' or 'quit'."""
    font     = pygame.font.SysFont(FONT_NAME, 36, bold=True)
    big_font = pygame.font.SysFont(FONT_NAME, 52, bold=True)
    small    = pygame.font.SysFont(FONT_NAME, 18)

    p1   = Paddle(20)
    p2   = Paddle(WINDOW_WIDTH - 20 - PADDLE_W)
    ball = Ball()

    game_over  = False
    winner_msg = ""

    while True:
        clock.tick(FPS)

        # ── Events ────────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if game_over:
                    if event.key == pygame.K_r:
                        p1 = Paddle(20)
                        p2 = Paddle(WINDOW_WIDTH - 20 - PADDLE_W)
                        ball = Ball()
                        game_over = False
                    if event.key == pygame.K_q:
                        return "menu"

        # ── Update ────────────────────────────────────────────────────────────
        if not game_over:
            keys = pygame.key.get_pressed()
            p1.move(pygame.K_w, pygame.K_s, keys)
            p2.move(pygame.K_UP, pygame.K_DOWN, keys)

            scorer = ball.update(p1, p2)
            if scorer == 1:
                p1.score += 1
                ball.reset()
            elif scorer == 2:
                p2.score += 1
                ball.reset()

            if p1.score >= WINNING_SCORE:
                winner_msg = "PLAYER 1 WINS!"
                game_over = True
            elif p2.score >= WINNING_SCORE:
                winner_msg = "PLAYER 2 WINS!"
                game_over = True

        # ── Draw ──────────────────────────────────────────────────────────────
        screen.fill(GREY)
        draw_court(screen)
        p1.draw(screen)
        p2.draw(screen)
        ball.draw(screen)
        draw_scores(screen, font, p1, p2)

        screen.blit(small.render("W/S", True, DARK_GREY), (25, WINDOW_HEIGHT - 25))
        screen.blit(small.render("↑/↓", True, DARK_GREY), (WINDOW_WIDTH - 50, WINDOW_HEIGHT - 25))
        screen.blit(small.render("ESC — Menu", True, DARK_GREY), (WINDOW_WIDTH // 2 - 50, WINDOW_HEIGHT - 25))

        if game_over:
            draw_overlay(screen, font, big_font, winner_msg, "R — Restart   Q — Menu")

        pygame.display.flip()
