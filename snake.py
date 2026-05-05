"""
snake.py
--------
Classic Snake game module for the Retro Arcade Collection.
Arrow keys to move. Eat food to grow. Don't hit walls or yourself!
"""

import pygame
import random
from constants import *
from sound_manager import play_sound
from high_scores import update_high_score, get_high_score
from particles import init_particles, emit_food_eaten, emit_game_over, update_particles, draw_particles, clear_particles

# Grid dimensions based on window size
GRID_COLS = WINDOW_WIDTH  // CELL_SIZE
GRID_ROWS = WINDOW_HEIGHT // CELL_SIZE
BASE_SNAKE_FPS = 10   # Base speed for Snake game

# Difficulty levels
DIFFICULTY_LEVELS = {
    "easy": {"speed_increment": 0, "max_fps": 8},
    "normal": {"speed_increment": 0.5, "max_fps": 15},
    "hard": {"speed_increment": 1.0, "max_fps": 20}
}

# Direction vectors (col change, row change)
UP    = ( 0, -1)
DOWN  = ( 0,  1)
LEFT  = (-1,  0)
RIGHT = ( 1,  0)


class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        cx, cy = GRID_COLS // 2, GRID_ROWS // 2
        self.body = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = RIGHT
        self.grow_next = False

    def change_direction(self, new_dir):
        opposite = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}
        if new_dir != opposite[self.direction]:
            self.direction = new_dir

    def move(self):
        dc, dr = self.direction
        hc, hr = self.body[0]
        self.body.insert(0, (hc + dc, hr + dr))
        if self.grow_next:
            self.grow_next = False
        else:
            self.body.pop()

    def grow(self):
        self.grow_next = True

    def collided(self):
        hc, hr = self.body[0]
        if not (0 <= hc < GRID_COLS and 0 <= hr < GRID_ROWS):
            return True
        return self.body[0] in self.body[1:]

    def draw(self, surface):
        for i, (c, r) in enumerate(self.body):
            rect = pygame.Rect(c * CELL_SIZE + 1, r * CELL_SIZE + 1,
                               CELL_SIZE - 2, CELL_SIZE - 2)
            pygame.draw.rect(surface, DARK_GREEN if i == 0 else GREEN, rect, border_radius=4)


class Food:
    def __init__(self, snake_body):
        self.pos = self._random(snake_body)

    def _random(self, snake_body):
        while True:
            p = (random.randint(0, GRID_COLS - 1), random.randint(0, GRID_ROWS - 1))
            if p not in snake_body:
                return p

    def respawn(self, snake_body):
        self.pos = self._random(snake_body)

    def draw(self, surface):
        c, r = self.pos
        rect = pygame.Rect(c * CELL_SIZE + 2, r * CELL_SIZE + 2,
                           CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(surface, RED, rect, border_radius=6)


def draw_grid(surface):
    for c in range(GRID_COLS):
        for r in range(GRID_ROWS):
            pygame.draw.rect(surface, DARK_GREY,
                             pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)


def run(screen, clock):
    """
    Run the Snake game. Returns when the player quits back to the menu.
    """
    font     = pygame.font.SysFont(FONT_NAME, 22)
    big_font = pygame.font.SysFont(FONT_NAME, 52, bold=True)
    
    # Initialize particle system
    init_particles()

    snake     = Snake()
    food      = Food(snake.body)
    score     = 0
    game_over = False
    paused    = False
    high_score = get_high_score("snake")
    difficulty = "normal"  # Default difficulty
    
    # Calculate current snake speed based on score and difficulty
    def get_snake_fps(score, difficulty):
        base_fps = BASE_SNAKE_FPS
        speed_increase = min(score * DIFFICULTY_LEVELS[difficulty]["speed_increment"], 
                           DIFFICULTY_LEVELS[difficulty]["max_fps"] - base_fps)
        return int(base_fps + speed_increase)

    # Snake moves at calculated FPS, not the main FPS
    move_timer    = 0
    snake_fps     = get_snake_fps(score, difficulty)
    move_interval = 1000 // snake_fps  # milliseconds between moves

    while True:
        dt = clock.tick(FPS)  # dt = milliseconds since last frame

        # ── Events ────────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key == pygame.K_p and not game_over:
                    paused = not paused
                # Difficulty selection (only when game is over or at start)
                if game_over or score == 0:
                    if event.key == pygame.K_1:
                        difficulty = "easy"
                    elif event.key == pygame.K_2:
                        difficulty = "normal"
                    elif event.key == pygame.K_3:
                        difficulty = "hard"
                if not game_over and not paused:
                    if event.key == pygame.K_UP:    snake.change_direction(UP)
                    if event.key == pygame.K_DOWN:  snake.change_direction(DOWN)
                    if event.key == pygame.K_LEFT:  snake.change_direction(LEFT)
                    if event.key == pygame.K_RIGHT: snake.change_direction(RIGHT)
                else:
                    if event.key == pygame.K_r:
                        snake.reset(); food = Food(snake.body); score = 0; game_over = False; paused = False
                        clear_particles()  # Clear particle effects
                        snake_fps = get_snake_fps(score, difficulty)
                        move_interval = 1000 // snake_fps
                    if event.key == pygame.K_q:
                        return "menu"

        # ── Update ────────────────────────────────────────────────────────────
        update_particles(dt)  # Update particle effects
        if not game_over and not paused:
            move_timer += dt
            if move_timer >= move_interval:
                move_timer = 0
                snake.move()
                if snake.body[0] == food.pos:
                    score += 1
                    snake.grow()
                    # Emit particle effect at food position
                    food_x = food.pos[0] * CELL_SIZE + CELL_SIZE // 2
                    food_y = food.pos[1] * CELL_SIZE + CELL_SIZE // 2
                    emit_food_eaten(food_x, food_y)
                    food.respawn(snake.body)
                    play_sound('eat')
                    # Update speed based on new score
                    snake_fps = get_snake_fps(score, difficulty)
                    move_interval = 1000 // snake_fps
                if snake.collided():
                    game_over = True
                    play_sound('game_over')
                    # Emit game over particle effect at snake head
                    head_x = snake.body[0][0] * CELL_SIZE + CELL_SIZE // 2
                    head_y = snake.body[0][1] * CELL_SIZE + CELL_SIZE // 2
                    emit_game_over(head_x, head_y)
                    # Update high score
                    is_new_high = update_high_score("snake", score)
                    if is_new_high:
                        high_score = score

        # ── Draw ──────────────────────────────────────────────────────────────
        screen.fill(GREY)
        draw_grid(screen)
        food.draw(screen)
        snake.draw(screen)
        draw_particles(screen)  # Draw particle effects
        
        screen.blit(font.render(f"Score: {score}", True, WHITE), (10, 10))
        screen.blit(font.render(f"High: {high_score}", True, DARK_GREY), (10, 35))
        screen.blit(font.render(f"Difficulty: {difficulty.title()}", True, DARK_GREY), (10, 60))
        screen.blit(font.render(f"Speed: {snake_fps} FPS", True, DARK_GREY), (10, 85))
        screen.blit(font.render("P — Pause", True, DARK_GREY), (WINDOW_WIDTH - 100, 10))
        screen.blit(font.render("ESC — Menu", True, DARK_GREY), (WINDOW_WIDTH - 100, 30))

        if paused:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))
            for text, colour, y in [
                (big_font.render("PAUSED", True, YELLOW), YELLOW, WINDOW_HEIGHT // 2 - 30),
                (font.render("P — Resume   ESC — Menu", True, WHITE), WHITE, WINDOW_HEIGHT // 2 + 20),
            ]:
                screen.blit(text, text.get_rect(center=(WINDOW_WIDTH // 2, y)))
        elif game_over:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))
            for text, colour, y in [
                (big_font.render("GAME OVER", True, RED),   RED,   WINDOW_HEIGHT // 2 - 90),
                (font.render(f"Score: {score}", True, WHITE), WHITE, WINDOW_HEIGHT // 2 - 40),
                (font.render(f"Difficulty: {difficulty.title()}", True, DARK_GREY), DARK_GREY, WINDOW_HEIGHT // 2 - 10),
                (font.render("1/2/3 — Difficulty   R — Restart   Q — Menu", True, DARK_GREEN), DARK_GREEN, WINDOW_HEIGHT // 2 + 25),
            ]:
                screen.blit(text, text.get_rect(center=(WINDOW_WIDTH // 2, y)))

        pygame.display.flip()
