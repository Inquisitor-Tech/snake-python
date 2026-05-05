"""
constants.py
------------
Shared settings used across all games in the arcade collection.
Changing values here affects every game at once.
"""

# ── Window ────────────────────────────────────────────────────────────────────
WINDOW_WIDTH  = 600
WINDOW_HEIGHT = 600
FPS           = 60
CELL_SIZE     = 20

# ── Colour Palette ────────────────────────────────────────────────────────────
BLACK       = (  0,   0,   0)
WHITE       = (255, 255, 255)
GREY        = ( 40,  40,  40)   # Background
DARK_GREY   = ( 60,  60,  60)   # Grid lines
GREEN       = ( 50, 200,  50)   # Snake / accents
DARK_GREEN  = ( 20, 140,  20)   # Snake head
RED         = (220,  50,  50)   # Food / ball / danger
YELLOW      = (240, 210,  50)   # Breakout bricks row 1
ORANGE      = (230, 130,  40)   # Breakout bricks row 2
CYAN        = ( 50, 210, 210)   # Breakout bricks row 3
WHITE_DIM   = (180, 180, 180)   # Paddles / UI elements

# ── Font ──────────────────────────────────────────────────────────────────────
FONT_NAME = "consolas"
