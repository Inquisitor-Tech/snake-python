"""
Snake Game
----------
A classic Snake game built with Python and Pygame.
Use arrow keys to move. Eat food to grow. Don't hit the walls or yourself!
"""

import pygame
import random
import sys

# ── Constants ────────────────────────────────────────────────────────────────

WINDOW_WIDTH  = 600
WINDOW_HEIGHT = 600
CELL_SIZE     = 20          # Size of each grid square in pixels
GRID_COLS     = WINDOW_WIDTH  // CELL_SIZE   # 30 columns
GRID_ROWS     = WINDOW_HEIGHT // CELL_SIZE   # 30 rows
FPS           = 10          # Frames per second — controls game speed

# Colours (R, G, B)
BLACK       = (  0,   0,   0)
WHITE       = (255, 255, 255)
GREEN       = ( 50, 200,  50)   # Snake body
DARK_GREEN  = ( 20, 140,  20)   # Snake head
RED         = (220,  50,  50)   # Food
GREY        = ( 40,  40,  40)   # Background
DARK_GREY   = ( 60,  60,  60)   # Grid lines

# Directions — stored as (column change, row change)
UP    = ( 0, -1)
DOWN  = ( 0,  1)
LEFT  = (-1,  0)
RIGHT = ( 1,  0)

# ── Snake class ───────────────────────────────────────────────────────────────

class Snake:
    def __init__(self):
        """Create a snake starting in the middle of the grid, moving right."""
        self.reset()

    def reset(self):
        """Reset the snake to its starting state."""
        start_col = GRID_COLS // 2
        start_row = GRID_ROWS // 2
        # The snake starts as 3 cells long
        self.body = [
            (start_col,     start_row),   # Head
            (start_col - 1, start_row),   # Middle
            (start_col - 2, start_row),   # Tail
        ]
        self.direction = RIGHT
        self.grow_next_turn = False       # Flag: should we grow on the next move?

    def change_direction(self, new_direction):
        """
        Change direction — but prevent the snake from reversing into itself.
        e.g. if moving RIGHT, ignore a LEFT input.
        """
        opposite = {
            UP: DOWN, DOWN: UP,
            LEFT: RIGHT, RIGHT: LEFT
        }
        if new_direction != opposite[self.direction]:
            self.direction = new_direction

    def move(self):
        """
        Move the snake one cell in the current direction.
        Returns the new head position.
        """
        head_col, head_row = self.body[0]
        dc, dr = self.direction
        new_head = (head_col + dc, head_row + dr)

        # Add new head at the front
        self.body.insert(0, new_head)

        # Remove the tail UNLESS the snake should grow this turn
        if self.grow_next_turn:
            self.grow_next_turn = False
        else:
            self.body.pop()

        return new_head

    def grow(self):
        """Tell the snake to grow on its next move."""
        self.grow_next_turn = True

    def check_collision(self):
        """
        Return True if the snake has collided with:
        - A wall (gone off screen)
        - Itself
        """
        head_col, head_row = self.body[0]

        # Wall collision
        if not (0 <= head_col < GRID_COLS and 0 <= head_row < GRID_ROWS):
            return True

        # Self collision — head is in the rest of the body
        if self.body[0] in self.body[1:]:
            return True

        return False

    def draw(self, surface):
        """Draw every cell of the snake onto the surface."""
        for i, (col, row) in enumerate(self.body):
            x = col * CELL_SIZE
            y = row * CELL_SIZE
            rect = pygame.Rect(x + 1, y + 1, CELL_SIZE - 2, CELL_SIZE - 2)

            # Draw the head in a darker green so it stands out
            colour = DARK_GREEN if i == 0 else GREEN
            pygame.draw.rect(surface, colour, rect, border_radius=4)


# ── Food class ────────────────────────────────────────────────────────────────

class Food:
    def __init__(self, snake_body):
        """Spawn food in a random cell that the snake isn't occupying."""
        self.position = self.random_position(snake_body)

    def random_position(self, snake_body):
        """Keep picking a random cell until we find one not occupied by the snake."""
        while True:
            col = random.randint(0, GRID_COLS - 1)
            row = random.randint(0, GRID_ROWS - 1)
            if (col, row) not in snake_body:
                return (col, row)

    def respawn(self, snake_body):
        """Move food to a new random position after it's been eaten."""
        self.position = self.random_position(snake_body)

    def draw(self, surface):
        """Draw the food as a red square."""
        col, row = self.position
        x = col * CELL_SIZE
        y = row * CELL_SIZE
        rect = pygame.Rect(x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(surface, RED, rect, border_radius=6)


# ── Drawing helpers ───────────────────────────────────────────────────────────

def draw_grid(surface):
    """Draw a subtle grid so the cells are visible."""
    for col in range(GRID_COLS):
        for row in range(GRID_ROWS):
            rect = pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(surface, DARK_GREY, rect, 1)


def draw_score(surface, font, score):
    """Render the score in the top-left corner."""
    text = font.render(f"Score: {score}", True, WHITE)
    surface.blit(text, (10, 10))


def draw_game_over(surface, font, big_font, score):
    """Draw a semi-transparent overlay with the Game Over message."""
    # Dark overlay
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    surface.blit(overlay, (0, 0))

    # "GAME OVER" heading
    title = big_font.render("GAME OVER", True, RED)
    title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
    surface.blit(title, title_rect)

    # Final score
    score_text = font.render(f"Final Score: {score}", True, WHITE)
    score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 10))
    surface.blit(score_text, score_rect)

    # Restart prompt
    restart_text = font.render("Press R to restart  |  Press Q to quit", True, DARK_GREEN)
    restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 55))
    surface.blit(restart_text, restart_rect)


# ── Main game loop ────────────────────────────────────────────────────────────

def main():
    pygame.init()

    # Create the window
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("🐍 Snake")

    clock = pygame.time.Clock()

    # Fonts
    font     = pygame.font.SysFont("consolas", 22)
    big_font = pygame.font.SysFont("consolas", 52, bold=True)

    # Create game objects
    snake = Snake()
    food  = Food(snake.body)
    score = 0
    game_over = False

    # ── Event / game loop ──────────────────────────────────────────────────────
    while True:

        # 1. Handle events (keyboard input, window close)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if not game_over:
                    # Arrow keys change direction
                    if event.key == pygame.K_UP:
                        snake.change_direction(UP)
                    elif event.key == pygame.K_DOWN:
                        snake.change_direction(DOWN)
                    elif event.key == pygame.K_LEFT:
                        snake.change_direction(LEFT)
                    elif event.key == pygame.K_RIGHT:
                        snake.change_direction(RIGHT)
                else:
                    # Game over controls
                    if event.key == pygame.K_r:
                        # Restart — reset everything
                        snake.reset()
                        food = Food(snake.body)
                        score = 0
                        game_over = False
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()

        # 2. Update game state (only if game is still running)
        if not game_over:
            snake.move()

            # Check if the snake ate the food
            if snake.body[0] == food.position:
                score += 1
                snake.grow()
                food.respawn(snake.body)

            # Check for collisions
            if snake.check_collision():
                game_over = True

        # 3. Draw everything
        screen.fill(GREY)           # Background
        draw_grid(screen)           # Grid lines
        food.draw(screen)           # Food
        snake.draw(screen)          # Snake
        draw_score(screen, font, score)  # Score

        if game_over:
            draw_game_over(screen, font, big_font, score)

        # 4. Push the frame to the screen
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
