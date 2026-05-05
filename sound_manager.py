"""
sound_manager.py
----------------
Simple sound effects system for the Retro Arcade Collection.
Generates sounds programmatically using pygame's sound capabilities.
"""

import pygame
import numpy as np
from constants import *

class SoundManager:
    def __init__(self):
        self.enabled = True
        self.sounds = {}
        self._generate_sounds()
    
    def _generate_sounds(self):
        """Generate simple sound effects programmatically."""
        sample_rate = 22050
        
        # Eat sound (Snake) - short beep
        self.sounds['eat'] = self._create_beep(frequency=800, duration=0.1)
        
        # Game over sound - descending tone
        self.sounds['game_over'] = self._create_descending_tone()
        
        # Paddle hit sound (Pong/Breakout) - mid tone
        self.sounds['paddle_hit'] = self._create_beep(frequency=400, duration=0.05)
        
        # Wall bounce sound - low tone
        self.sounds['wall_bounce'] = self._create_beep(frequency=200, duration=0.05)
        
        # Brick break sound - crunchy sound
        self.sounds['brick_break'] = self._create_brick_break()
        
        # Score sound - ascending tone
        self.sounds['score'] = self._create_ascending_tone()
        
        # Menu select sound
        self.sounds['menu_select'] = self._create_beep(frequency=600, duration=0.08)
        
        # Menu move sound
        self.sounds['menu_move'] = self._create_beep(frequency=300, duration=0.03)
    
    def _create_beep(self, frequency, duration):
        """Create a simple beep sound."""
        sample_rate = 22050
        samples = int(sample_rate * duration)
        waves = np.sin(2 * np.pi * frequency * np.arange(samples) / sample_rate)
        waves = (waves * 32767).astype(np.int16)
        # Create C-contiguous stereo array
        stereo_waves = np.zeros((samples, 2), dtype=np.int16)
        stereo_waves[:, 0] = waves
        stereo_waves[:, 1] = waves
        return pygame.sndarray.make_sound(stereo_waves)
    
    def _create_descending_tone(self):
        """Create a descending tone for game over."""
        sample_rate = 22050
        duration = 0.5
        samples = int(sample_rate * duration)
        frequencies = np.linspace(800, 200, samples)
        waves = np.sin(2 * np.pi * frequencies * np.arange(samples) / sample_rate)
        waves = (waves * 32767).astype(np.int16)
        stereo_waves = np.zeros((samples, 2), dtype=np.int16)
        stereo_waves[:, 0] = waves
        stereo_waves[:, 1] = waves
        return pygame.sndarray.make_sound(stereo_waves)
    
    def _create_ascending_tone(self):
        """Create an ascending tone for scoring."""
        sample_rate = 22050
        duration = 0.2
        samples = int(sample_rate * duration)
        frequencies = np.linspace(400, 800, samples)
        waves = np.sin(2 * np.pi * frequencies * np.arange(samples) / sample_rate)
        waves = (waves * 32767).astype(np.int16)
        stereo_waves = np.zeros((samples, 2), dtype=np.int16)
        stereo_waves[:, 0] = waves
        stereo_waves[:, 1] = waves
        return pygame.sndarray.make_sound(stereo_waves)
    
    def _create_brick_break(self):
        """Create a crunchy brick break sound."""
        sample_rate = 22050
        duration = 0.1
        samples = int(sample_rate * duration)
        noise = np.random.normal(0, 0.1, samples)
        waves = np.sin(2 * np.pi * 600 * np.arange(samples) / sample_rate) + noise
        waves = (waves * 32767).astype(np.int16)
        stereo_waves = np.zeros((samples, 2), dtype=np.int16)
        stereo_waves[:, 0] = waves
        stereo_waves[:, 1] = waves
        return pygame.sndarray.make_sound(stereo_waves)
    
    def play(self, sound_name):
        """Play a sound effect by name."""
        if self.enabled and sound_name in self.sounds:
            self.sounds[sound_name].play()
    
    def toggle(self):
        """Toggle sound on/off."""
        self.enabled = not self.enabled
        return self.enabled

# Global sound manager instance
sound_manager = None

def init_sounds():
    """Initialize the sound system."""
    global sound_manager
    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        sound_manager = SoundManager()
        return True
    except:
        print("Warning: Sound system could not be initialized")
        sound_manager = SoundManager()
        sound_manager.enabled = False
        return False

def play_sound(sound_name):
    """Play a sound effect."""
    if sound_manager:
        sound_manager.play(sound_name)
