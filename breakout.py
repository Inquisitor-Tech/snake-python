"""
breakout.py
-----------
Breakout (Brick Breaker) module for the Retro Arcade Collection.

LEFT / RIGHT arrow keys to move the paddle.
Smash all the bricks to win!
"""

import pygame
from constants import *

PADDLE_W     = 90
PADDLE_H     = 14
PADDLE_Y     = WINDOW_HEIGHT - 50
PADDLE_SPEED = 6

BALL_SIZE    = 10
BALL_SPEED   = 5

# Brick grid layout
BRICK_COLS   = 10
BRICK_ROWS   = 5
BRICK_W      = WINDOW_WIDTH // BRICK_COLS
BRICK_H      = 24
BRICK_TOP    = 60    # Y offset for the top row of bricks

# Colours per brick row (top to bottom)
ROW_COLOURS  = [RED, ORANGE, YELLOW, CYAN, GREEN]


class Paddle:
    def __init__(self):
        self.rect = pygame.Rect(
            WINDOW_WIDTH // 2 - PADDLE_W // 2,
            PADDLE_Y, PADDLE_W, PADDLE_H
        )

    def update(self, keys):
        if keys[pygame.K_LEFT]  and self.rect.left  > 0:
            self.rect.x -= PADDLE_SPEED
        if keys[pygame.K_RIGHT] and self.rect.right < WINDOW_WIDTH:
            self.rect.x += PADDLE_SPEED

    def draw(self, surface):
        pygame.draw.rect(surface, WHITE_DIM, self.rect, border_radius=6)


class Ball:
    def __init__(self):
        self.reset()

    def reset(self):
        self.rect = pygame.Rect(
            WINDOW_WIDTH  // 2 - BALL_SIZE // 2,
            PADDLE_Y - BALL_SIZE - 2,
            BALL_SIZE, BALL_SIZE
        )
        self.vx = BALL_SPEED
        self.vy = -BALL_SPEED
        self.launched = False

    def launch(self):
        self.launched = True

    def update(self, paddle, bricks):
        """
        Move ball, handle bounces and collisions.
        Returns: 'dead' if ball falls off screen, 'hit' if brick was hit, else None.
        """
        if not self.launched:
            # Sit on top of paddle before launch
            self.rect.centerx = paddle.rect.centerx
            return None

        self.rect.x += self.vx
        self.rect.y += self.vy

        # Wall bounces
        if self.rect.left <= 0:
            self.rect.left = 0
            self.vx *= -1
        if self.rect.right >= WINDOW_WIDTH:
            self.rect.right = WINDOW_WIDTH
            self.vx *= -1
        if self.rect.top <= 0:
            self.rect.top = 0
            self.vy *= -1

        # Fell off bottom
        if self.rect.top > WINDOW_HEIGHT:
            return "dead"

        # Paddle bounce
        if self.rect.colliderect(paddle.rect) and self.vy > 0:
            self.rect.bottom = paddle.rect.top
            # Angle based on where it hits the paddle
            offset = (self.rect.centerx - paddle.rect.centerx) / (PADDLE_W / 2)
            self.vx = int(offset * BALL_SPEED * 1.5)
            if self.vx == 0:
                self.vx = 1
            self.vy = -BALL_SPEED

        # Brick collisions
        for brick in bricks[:]:
            if self.rect.colliderect(brick.rect):
                # Bounce direction based on where we came from
                if abs(self.rect.bottom - brick.rect.top)   < 8 or \
                   abs(self.rect.top    - brick.rect.bottom) < 8:
                    self.vy *= -1
                else:
                    self.vx *= -1
                bricks.remove(brick)
                return "hit"

        return None

    def draw(self, surface):
        pygame.draw.ellipse(surface, RED, self.rect)


class Brick:
    def __init__(self, col, row):
        self.rect = pygame.Rect(
            col * BRICK_W + 2,
            BRICK_TOP + row * (BRICK_H + 4) + 2,
            BRICK_W - 4, BRICK_H
        )
        self.colour = ROW_COLOURS[row % len(ROW_COLOURS)]

    def draw(self, surface):
        pygame.draw.rect(surface, self.colour, self.rect, border_radius=3)
        # Subtle highlight on top edge
        pygame.draw.line(surface, WHITE,
                         (self.rect.left + 3, self.rect.top + 2),
                         (self.rect.right - 3, self.rect.top + 2), 1)


def make_bricks():
    return [Brick(c, r) for r in range(BRICK_ROWS) for c in range(BRICK_COLS)]


def draw_grid(surface):
    for r in range(0, WINDOW_HEIGHT, CELL_SIZE):
        pygame.draw.rect(surface, DARK_GREY,
                         pygame.Rect(0, r, WINDOW_WIDTH, CELL_SIZE), 1)


def draw_overlay(surface, font, big_font, message, sub):
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    surface.blit(overlay, (0, 0))
    title = big_font.render(message, True, GREEN if "WIN" in message else RED)
    surface.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 40)))
    hint = font.render(sub, True, WHITE_DIM)
    surface.blit(hint, hint.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30)))


def run(screen, clock):
    """Run the Breakout game. Returns 'menu' or 'quit'."""
    font     = pygame.font.SysFont(FONT_NAME, 22)
    big_font = pygame.font.SysFont(FONT_NAME, 52, bold=True)

    paddle    = Paddle()
    ball      = Ball()
    bricks    = make_bricks()
    score     = 0
    lives     = 3
    game_over = False
    won       = False

    while True:
        clock.tick(FPS)

        # ── Events ────────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if not game_over and not ball.launched:
                    if event.key == pygame.K_SPACE:
                        ball.launch()
                if game_over:
                    if event.key == pygame.K_r:
                        paddle = Paddle(); ball = Ball()
                        bricks = make_bricks(); score = 0; lives = 3
                        game_over = False; won = False
                    if event.key == pygame.K_q:
                        return "menu"

        # ── Update ────────────────────────────────────────────────────────────
        if not game_over:
            keys = pygame.key.get_pressed()
            paddle.update(keys)
            result = ball.update(paddle, bricks)

            if result == "hit":
                score += 10
            elif result == "dead":
                lives -= 1
                if lives <= 0:
                    game_over = True
                else:
                    ball.reset()

            if not bricks:
                won = True
                game_over = True

        # ── Draw ──────────────────────────────────────────────────────────────
        screen.fill(GREY)
        draw_grid(screen)

        for brick in bricks:
            brick.draw(screen)

        paddle.draw(screen)
        ball.draw(screen)

        screen.blit(font.render(f"Score: {score}", True, WHITE), (10, 10))
        screen.blit(font.render(f"Lives: {'■ ' * lives}", True, GREEN), (WINDOW_WIDTH // 2 - 50, 10))
        screen.blit(font.render("ESC — Menu", True, DARK_GREY), (WINDOW_WIDTH - 130, 10))

        if not ball.launched and not game_over:
            hint = font.render("SPACE to launch", True, DARK_GREY)
            screen.blit(hint, hint.get_rect(center=(WINDOW_WIDTH // 2, PADDLE_Y - 30)))

        if game_over:
            msg = "YOU WIN!" if won else "GAME OVER"
            draw_overlay(screen, font, big_font, msg, "R — Restart   Q — Menu")

        pygame.display.flip()
