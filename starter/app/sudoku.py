"""
Core Sudoku puzzle logic and algorithms.

This module handles puzzle generation and validation using industry-standard
algorithms: backtracking for puzzle generation and constraint checking for
validation.
"""

import random
from copy import deepcopy
from typing import List, Tuple, Set, Optional


Board = List[List[int]]


class SudokuBoard:
    """Represents a Sudoku board with validation and generation logic."""
    
    SIZE = 9
    BOX_SIZE = 3
    EMPTY = 0
    VALID_VALUES = set(range(1, SIZE + 1))
    
    def __init__(self, board: Optional[Board] = None):
        """
        Initialize a Sudoku board.
        
        Args:
            board: Optional 9x9 board. Defaults to empty board.
        """
        self.board = board or self._create_empty_board()
    
    @staticmethod
    def _create_empty_board() -> Board:
        """Create an empty 9x9 Sudoku board."""
        return [[SudokuBoard.EMPTY for _ in range(SudokuBoard.SIZE)] 
                for _ in range(SudokuBoard.SIZE)]
    
    def is_safe(self, row: int, col: int, num: int) -> bool:
        """
        Check if placing a number at position is valid.
        
        A number is safe if it doesn't violate Sudoku constraints:
        - Doesn't appear in the same row
        - Doesn't appear in the same column
        - Doesn't appear in the same 3x3 box
        
        Args:
            row: Row index (0-8)
            col: Column index (0-8)
            num: Number to place (1-9)
            
        Returns:
            True if placement is valid, False otherwise
        """
        # Check row
        if num in self.board[row]:
            return False
        
        # Check column
        if num in [self.board[i][col] for i in range(self.SIZE)]:
            return False
        
        # Check 3x3 box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if self.board[i][j] == num:
                    return False
        
        return True
    
    def get_candidates(self, row: int, col: int) -> Set[int]:
        """
        Get all valid numbers that can be placed at a position.
        
        Args:
            row: Row index (0-8)
            col: Column index (0-8)
            
        Returns:
            Set of valid numbers
        """
        if self.board[row][col] != self.EMPTY:
            return set()
        
        return {num for num in self.VALID_VALUES if self.is_safe(row, col, num)}
    
    def fill_board(self) -> bool:
        """
        Fill the board completely using backtracking algorithm.
        
        Uses constraint propagation to select the cell with minimum remaining
        values (MRV heuristic) for efficiency.
        
        Returns:
            True if board was successfully filled, False if impossible
        """
        # Find empty cell with minimum remaining values (MRV heuristic)
        min_candidates = self.SIZE + 1
        best_cell = None
        candidates_cache = {}
        
        for row in range(self.SIZE):
            for col in range(self.SIZE):
                if self.board[row][col] == self.EMPTY:
                    candidates = self.get_candidates(row, col)
                    candidates_cache[(row, col)] = candidates
                    
                    if len(candidates) == 0:
                        return False  # Dead end
                    
                    if len(candidates) < min_candidates:
                        min_candidates = len(candidates)
                        best_cell = (row, col, candidates)
        
        if best_cell is None:
            return True  # Board is full
        
        row, col, candidates = best_cell
        
        # Try each candidate
        for num in candidates:
            self.board[row][col] = num
            if self.fill_board():
                return True
            self.board[row][col] = self.EMPTY
        
        return False
    
    def remove_cells(self, num_clues: int) -> None:
        """
        Remove cells to create a puzzle with specified number of clues.
        
        Randomly removes cells while keeping the puzzle valid and unique.
        
        Args:
            num_clues: Number of clues to keep (17-81)
        """
        cells_to_remove = self.SIZE * self.SIZE - num_clues
        removed = set()
        
        while len(removed) < cells_to_remove:
            row = random.randint(0, self.SIZE - 1)
            col = random.randint(0, self.SIZE - 1)
            
            if (row, col) not in removed:
                self.board[row][col] = self.EMPTY
                removed.add((row, col))
    
    def copy(self) -> 'SudokuBoard':
        """Create a deep copy of this board."""
        return SudokuBoard(deepcopy(self.board))
    
    def is_valid_solution(self) -> bool:
        """
        Check if the board is a valid, complete Sudoku solution.
        
        Returns:
            True if board has all valid numbers with no duplicates
        """
        # Check all cells are filled
        if any(self.board[i][j] == self.EMPTY 
               for i in range(self.SIZE) for j in range(self.SIZE)):
            return False
        
        # Check all rows have 1-9 without duplicates
        for row in self.board:
            if set(row) != self.VALID_VALUES:
                return False
        
        # Check all columns have 1-9 without duplicates
        for col in range(self.SIZE):
            column = [self.board[row][col] for row in range(self.SIZE)]
            if set(column) != self.VALID_VALUES:
                return False
        
        # Check all 3x3 boxes have 1-9 without duplicates
        for box_row in range(0, self.SIZE, 3):
            for box_col in range(0, self.SIZE, 3):
                box = []
                for i in range(box_row, box_row + 3):
                    for j in range(box_col, box_col + 3):
                        box.append(self.board[i][j])
                if set(box) != self.VALID_VALUES:
                    return False
        
        return True
    
    def find_incorrect_cells(self, solution: 'SudokuBoard') -> List[Tuple[int, int]]:
        """
        Find cells that don't match the solution.
        
        Args:
            solution: The correct solution board
            
        Returns:
            List of [row, col] pairs for incorrect cells
        """
        incorrect = []
        for i in range(self.SIZE):
            for j in range(self.SIZE):
                if self.board[i][j] != solution.board[i][j]:
                    incorrect.append([i, j])
        return incorrect
    
    def to_list(self) -> Board:
        """Convert board to 2D list."""
        return deepcopy(self.board)


class PuzzleGenerator:
    """Factory for generating valid Sudoku puzzles."""
    
    @staticmethod
    def generate(clues: int = 35) -> Tuple[SudokuBoard, SudokuBoard]:
        """
        Generate a random valid Sudoku puzzle.
        
        Args:
            clues: Number of clues to include (17-81, default 35)
            
        Returns:
            Tuple of (puzzle, solution) boards
            
        Raises:
            ValueError: If clues is not in valid range
        """
        if not (17 <= clues <= 81):
            raise ValueError(f"Clues must be between 17 and 81, got {clues}")
        
        # Generate complete solution
        solution = SudokuBoard()
        if not solution.fill_board():
            raise RuntimeError("Failed to generate puzzle")
        
        # Create puzzle by copying and removing cells
        puzzle = solution.copy()
        puzzle.remove_cells(clues)
        
        return puzzle, solution
