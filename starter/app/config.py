"""
Configuration settings for the Sudoku application.
"""

import os
from enum import Enum


class DifficultyLevel(Enum):
    """Difficulty levels for Sudoku puzzles."""
    EASY = 50      # More clues = easier
    MEDIUM = 35    # Standard difficulty
    HARD = 20      # Fewer clues = harder


class Config:
    """Base configuration."""
    
    # Flask settings
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
    
    # CORS settings
    CORS_HEADERS = 'Content-Type'
    
    # Sudoku settings
    BOARD_SIZE = 9
    BOX_SIZE = 3
    DEFAULT_DIFFICULTY = DifficultyLevel.MEDIUM.value
    DIFFICULTIES = {
        'easy': DifficultyLevel.EASY.value,
        'medium': DifficultyLevel.MEDIUM.value,
        'hard': DifficultyLevel.HARD.value,
    }


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    SECRET_KEY = 'test-secret-key'


class ProductionConfig(Config):
    """Production configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        raise ValueError('SECRET_KEY environment variable must be set in production')
