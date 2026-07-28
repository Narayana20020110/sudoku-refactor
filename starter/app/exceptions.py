"""
Custom exceptions for the Sudoku application.
"""


class SudokuException(Exception):
    """Base exception for Sudoku-related errors."""
    pass


class InvalidPuzzleException(SudokuException):
    """Raised when puzzle generation fails or puzzle is invalid."""
    pass


class GameStateException(SudokuException):
    """Raised when game state is invalid (e.g., no game in progress)."""
    pass


class InvalidMoveException(SudokuException):
    """Raised when a move violates Sudoku rules."""
    pass
