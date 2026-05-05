"""
particles.py
-------------
Simple particle effects system for the Retro Arcade Collection.
Creates visual effects for game events like eating food, collisions, etc.
"""

import pygame
import random
import math
from constants import *

class Particle:
    def __init__(self, x, y, color, velocity, lifetime, size=3):
        self.x = x
        self.y = y
        self.color = color
        self.vx, self.vy = velocity
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size
    
    def update(self, dt):
        """Update particle position and lifetime."""
        self.x += self.vx * dt / 16  # Normalize to 60 FPS
        self.y += self.vy * dt / 16
        self.lifetime -= dt / 1000.0  # Convert ms to seconds
        
        # Apply gravity effect (optional)
        self.vy += 0.1
        
        # Fade out effect
        return self.lifetime > 0
    
    def draw(self, surface):
        """Draw the particle with fade effect."""
        if self.lifetime > 0:
            alpha = self.lifetime / self.max_lifetime
            size = int(self.size * alpha)
            if size > 0:
                color = tuple(int(c * alpha) for c in self.color)
                pygame.draw.circle(surface, color, (int(self.x), int(self.y)), size)

class ParticleSystem:
    def __init__(self):
        self.particles = []
    
    def emit(self, x, y, color, count=10, speed_range=(2, 8), lifetime_range=(0.5, 1.5)):
        """Emit particles at a specific position."""
        for _ in range(count):
            # Random angle and speed
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(*speed_range)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            
            # Random lifetime and size
            lifetime = random.uniform(*lifetime_range)
            size = random.randint(2, 5)
            
            particle = Particle(x, y, color, (vx, vy), lifetime, size)
            self.particles.append(particle)
    
    def emit_food_eaten(self, x, y):
        """Special effect for food being eaten."""
        # Create explosion effect with food color
        self.emit(x, y, RED, count=15, speed_range=(3, 10), lifetime_range=(0.3, 0.8))
        # Add some sparkles
        self.emit(x, y, YELLOW, count=8, speed_range=(2, 6), lifetime_range=(0.2, 0.5))
    
    def emit_game_over(self, x, y):
        """Special effect for game over."""
        # Create falling particles
        for _ in range(20):
            vx = random.uniform(-2, 2)
            vy = random.uniform(-8, -2)
            lifetime = random.uniform(1.0, 2.0)
            particle = Particle(x, y, RED, (vx, vy), lifetime, random.randint(3, 6))
            self.particles.append(particle)
    
    def update(self, dt):
        """Update all particles."""
        self.particles = [p for p in self.particles if p.update(dt)]
    
    def draw(self, surface):
        """Draw all particles."""
        for particle in self.particles:
            particle.draw(surface)
    
    def clear(self):
        """Clear all particles."""
        self.particles.clear()

# Global particle system instance
particle_system = None

def init_particles():
    """Initialize the particle system."""
    global particle_system
    particle_system = ParticleSystem()
    return particle_system

def emit_food_eaten(x, y):
    """Emit food eaten particles."""
    if particle_system:
        particle_system.emit_food_eaten(x, y)

def emit_game_over(x, y):
    """Emit game over particles."""
    if particle_system:
        particle_system.emit_game_over(x, y)

def update_particles(dt):
    """Update all particles."""
    if particle_system:
        particle_system.update(dt)

def draw_particles(surface):
    """Draw all particles."""
    if particle_system:
        particle_system.draw(surface)

def clear_particles():
    """Clear all particles."""
    if particle_system:
        particle_system.clear()
