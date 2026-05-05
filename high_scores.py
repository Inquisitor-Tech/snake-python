"""
high_scores.py
--------------
High score management system for the Retro Arcade Collection.
Persists scores across sessions using JSON storage.
"""

import json
import os
from datetime import datetime
from constants import *

class HighScoreManager:
    def __init__(self, scores_file="high_scores.json"):
        self.scores_file = scores_file
        self.scores = self._load_scores()
    
    def _load_scores(self):
        """Load high scores from file, return default structure if file doesn't exist."""
        if os.path.exists(self.scores_file):
            try:
                with open(self.scores_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        
        # Default structure
        return {
            "snake": {"high_score": 0, "last_played": None},
            "pong": {"high_score": 0, "last_played": None},
            "breakout": {"high_score": 0, "last_played": None},
            "overall": {"total_games": 0, "total_score": 0}
        }
    
    def _save_scores(self):
        """Save high scores to file."""
        try:
            with open(self.scores_file, 'w') as f:
                json.dump(self.scores, f, indent=2)
            return True
        except IOError:
            return False
    
    def update_score(self, game_name, score):
        """Update the high score for a specific game."""
        if game_name not in self.scores:
            return False
        
        current_high = self.scores[game_name]["high_score"]
        if score > current_high:
            self.scores[game_name]["high_score"] = score
            self.scores[game_name]["last_played"] = datetime.now().isoformat()
            self._save_scores()
            return True  # New high score
        
        self.scores[game_name]["last_played"] = datetime.now().isoformat()
        self._save_scores()
        return False
    
    def get_high_score(self, game_name):
        """Get the high score for a specific game."""
        return self.scores.get(game_name, {}).get("high_score", 0)
    
    def get_all_scores(self):
        """Get all high scores."""
        return {
            "snake": self.get_high_score("snake"),
            "pong": self.get_high_score("pong"),
            "breakout": self.get_high_score("breakout")
        }
    
    def update_overall_stats(self, game_name, score):
        """Update overall game statistics."""
        self.scores["overall"]["total_games"] += 1
        self.scores["overall"]["total_score"] += score
        self._save_scores()

# Global high score manager instance
high_score_manager = None

def init_high_scores():
    """Initialize the high score system."""
    global high_score_manager
    high_score_manager = HighScoreManager()
    return high_score_manager

def update_high_score(game_name, score):
    """Update high score for a game."""
    if high_score_manager:
        is_new_high = high_score_manager.update_score(game_name, score)
        high_score_manager.update_overall_stats(game_name, score)
        return is_new_high
    return False

def get_high_score(game_name):
    """Get high score for a game."""
    if high_score_manager:
        return high_score_manager.get_high_score(game_name)
    return 0

def get_all_high_scores():
    """Get all high scores."""
    if high_score_manager:
        return high_score_manager.get_all_scores()
    return {"snake": 0, "pong": 0, "breakout": 0}
