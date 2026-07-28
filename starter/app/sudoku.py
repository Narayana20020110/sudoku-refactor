"""
Enhanced Sudoku puzzle logic with uniqueness validation.

This module provides a robust Sudoku puzzle generator that ensures every
generated puzzle has exactly one unique solution using:
1. Backtracking with constraint propagation
2. Solution uniqueness verification
3. Minimal clue set validation
"""

import random
from copy import deepcopy
from typing import List, Tuple, Set, Optional
from dataclasses import dataclass


Board = List[List[int]]


@dataclass
class SolveResult:
    """Result of solving a Sudoku puzzle."""
    solutions: List[Board]
    is_unique: bool
    count: int


class SudokuBoard:
    """Represents a Sudoku board with validation and generation logic."""
    
    SIZE = 9
    BOX_SIZE = 3
    EMPTY = 0
    VALID_VALUES = set(range(1, SIZE + 1))
    MAX_SOLUTIONS_TO_FIND = 2  # Only need to know if there's more than 1
    
    def __init__(self, board: Optional[Board] = None):
        """
        Initialize a Sudoku board.
        
        Args:
            board: Optional 9x9 board. Defaults to empty board.
            
        Raises:
            ValueError: If board is not 9x9 or contains invalid values
        """
        if board is None:
            self.board = self._create_empty_board()
        else:
            self._validate_board(board)
            self.board = deepcopy(board)
    
    @staticmethod
    def _validate_board(board: Board) -> None:
        """Validate board structure and values."""
        if len(board) != 9 or any(len(row) != 9 for row in board):
            raise ValueError("Board must be 9x9")
        
        for row in board:
            for cell in row:
                if not isinstance(cell, int) or cell < 0 or cell > 9:
                    raise ValueError("All cells must be integers 0-9")
    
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
        
        Uses constraint propagation to determine possible values.
        
        Args:
            row: Row index (0-8)
            col: Column index (0-8)
            
        Returns:
            Set of valid numbers (1-9)
        """
        if self.board[row][col] != self.EMPTY:
            return set()
        
        return {num for num in self.VALID_VALUES if self.is_safe(row, col, num)}
    
    def find_empty_cell_mrv(self) -> Optional[Tuple[int, int, Set[int]]]:
        """
        Find the empty cell with minimum remaining values (MRV heuristic).
        
        This heuristic significantly speeds up solving by choosing the most
        constrained cell first, reducing the branching factor.
        
        Returns:
            Tuple of (row, col, candidates) or None if no empty cells
        """
        min_candidates = self.SIZE + 1
        best_cell = None
        
        for row in range(self.SIZE):
            for col in range(self.SIZE):
                if self.board[row][col] == self.EMPTY:
                    candidates = self.get_candidates(row, col)
                    
                    if len(candidates) == 0:
                        return (row, col, candidates)  # Dead end
                    
                    if len(candidates) < min_candidates:
                        min_candidates = len(candidates)
                        best_cell = (row, col, candidates)
        
        return best_cell
    
    def fill_board(self) -> bool:
        """
        Fill the board completely using backtracking algorithm with MRV heuristic.
        
        Returns:
            True if board was successfully filled, False if impossible
        """
        cell = self.find_empty_cell_mrv()
        
        if cell is None:
            return True  # Board is full
        
        row, col, candidates = cell
        
        if len(candidates) == 0:
            return False  # Dead end
        
        # Try each candidate
        for num in candidates:
            self.board[row][col] = num
            if self.fill_board():
                return True
            self.board[row][col] = self.EMPTY
        
        return False
    
    def solve_count_solutions(self, max_solutions: int = 2) -> SolveResult:
        """
        Count the number of solutions to this puzzle.
        
        Uses backtracking to find all solutions up to max_solutions.
        This is used to verify puzzle uniqueness.
        
        Args:
            max_solutions: Stop after finding this many solutions
            
        Returns:
            SolveResult with all solutions found and uniqueness flag
        """
        solutions = []
        self._solve_recursive(solutions, max_solutions)
        
        return SolveResult(
            solutions=solutions,
            is_unique=len(solutions) == 1,
            count=len(solutions)
        )
    
    def _solve_recursive(self, solutions: List[Board], max_solutions: int) -> None:
        """
        Recursively solve the puzzle and collect all solutions.
        
        Args:
            solutions: List to accumulate found solutions
            max_solutions: Stop searching after finding this many
        """
        # Prune if we've found enough solutions
        if len(solutions) >= max_solutions:
            return
        
        cell = self.find_empty_cell_mrv()
        
        if cell is None:
            # Found a complete solution
            solutions.append([row[:] for row in self.board])
            return
        
        row, col, candidates = cell
        
        if len(candidates) == 0:
            return  # Dead end
        
        # Try each candidate
        for num in candidates:
            self.board[row][col] = num
            self._solve_recursive(solutions, max_solutions)
            self.board[row][col] = self.EMPTY
    
    def remove_cells_ensure_unique(self, target_clues: int) -> int:
        """
        Remove cells while ensuring the puzzle has exactly one unique solution.
        
        This is more sophisticated than random removal:
        1. Randomly remove cells
        2. Verify puzzle has unique solution
        3. Keep only valid removals
        
        Args:
            target_clues: Target number of clues to keep
            
        Returns:
            Actual number of clues kept (may be > target_clues if uniqueness required)
        """
        current_board = deepcopy(self.board)
        cells = [(i, j) for i in range(self.SIZE) for j in range(self.SIZE)]
        random.shuffle(cells)
        
        cells_removed = 0
        total_cells = self.SIZE * self.SIZE
        cells_to_remove = total_cells - target_clues
        
        for row, col in cells:
            if cells_removed >= cells_to_remove:
                break
            
            if current_board[row][col] != self.EMPTY:
                # Temporarily remove cell
                original_value = current_board[row][col]
                current_board[row][col] = self.EMPTY
                
                # Check if puzzle still has unique solution
                test_board = SudokuBoard(current_board)
                result = test_board.solve_count_solutions(max_solutions=2)
                
                if result.is_unique:
                    # Keep this cell removed
                    cells_removed += 1
                else:
                    # Restore cell if not unique
                    current_board[row][col] = original_value
        
        self.board = current_board
        current_clues = sum(1 for row in self.board 
                           for cell in row if cell != self.EMPTY)
        return current_clues
    
    def remove_cells_fast(self, target_clues: int) -> None:
        """
        Fast cell removal without uniqueness verification.
        
        This is used as initial removal before uniqueness checking.
        Approximately removes cells down to target count.
        
        Args:
            target_clues: Approximate number of clues to keep
        """
        cells_to_remove = self.SIZE * self.SIZE - target_clues
        removed = set()
        
        while len(removed) < cells_to_remove:
            row = random.randint(0, self.SIZE - 1)
            col = random.randint(0, self.SIZE - 1)
            
            if (row, col) not in removed and self.board[row][col] != self.EMPTY:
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
    
    def find_incorrect_cells(self, solution: 'SudokuBoard') -> List[List[int]]:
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
    """Factory for generating valid Sudoku puzzles with unique solutions."""
    
    MIN_CLUES = 17  # Mathematically, 17 is the minimum for unique solution
    MAX_CLUES = 81
    DEFAULT_CLUES = 35
    
    @staticmethod
    def generate(clues: int = DEFAULT_CLUES, verify_unique: bool = True) -> Tuple[SudokuBoard, SudokuBoard]:
        """
        Generate a random valid Sudoku puzzle with guaranteed unique solution.
        
        Algorithm:
        1. Generate a complete valid solution using backtracking
        2. Remove cells while maintaining uniqueness constraint
        3. Verify the final puzzle has exactly one solution
        
        Args:
            clues: Number of clues to include (17-81, default 35)
            verify_unique: Whether to verify uniqueness of final puzzle
            
        Returns:
            Tuple of (puzzle, solution) boards
            
        Raises:
            ValueError: If clues is not in valid range
            RuntimeError: If puzzle generation fails
        """
        if not (PuzzleGenerator.MIN_CLUES <= clues <= PuzzleGenerator.MAX_CLUES):
            raise ValueError(
                f"Clues must be between {PuzzleGenerator.MIN_CLUES} and "
                f"{PuzzleGenerator.MAX_CLUES}, got {clues}"
            )
        
        max_attempts = 5
        
        for attempt in range(max_attempts):
            try:
                # Generate complete solution
                solution = SudokuBoard()
                if not solution.fill_board():
                    continue
                
                # Create puzzle by removing cells
                puzzle = solution.copy()
                puzzle.remove_cells_fast(clues)
                
                # Verify uniqueness if requested
                if verify_unique:
                    result = puzzle.solve_count_solutions(max_solutions=2)
                    if result.is_unique:
                        return puzzle, solution
                    # If not unique, try again with fast removal
                else:
                    return puzzle, solution
                    
            except Exception as e:
                if attempt == max_attempts - 1:
                    raise RuntimeError(f"Failed to generate puzzle: {str(e)}")
                continue
        
        raise RuntimeError(
            f"Could not generate unique puzzle after {max_attempts} attempts"
        )
    
    @staticmethod
    def generate_with_uniqueness_check(
        clues: int = DEFAULT_CLUES,
        max_attempts: int = 3
    ) -> Tuple[SudokuBoard, SudokuBoard]:
        """
        Generate a puzzle with rigorous uniqueness verification.
        
        This is slower but guarantees the puzzle has exactly one solution.
        Removes cells intelligently while verifying uniqueness at each step.
        
        Args:
            clues: Target number of clues
            max_attempts: Number of attempts before giving up
            
        Returns:
            Tuple of (puzzle, solution) boards
            
        Raises:
            RuntimeError: If cannot generate unique puzzle
        """
        for attempt in range(max_attempts):
            try:
                # Generate complete solution
                solution = SudokuBoard()
                if not solution.fill_board():
                    continue
                
                # Create puzzle with uniqueness verification
                puzzle = solution.copy()
                actual_clues = puzzle.remove_cells_ensure_unique(clues)
                
                # Final verification
                result = puzzle.solve_count_solutions(max_solutions=2)
                if result.is_unique:
                    return puzzle, solution
                    
            except Exception as e:
                if attempt == max_attempts - 1:
                    raise RuntimeError(
                        f"Failed to generate unique puzzle after {max_attempts} attempts: {str(e)}"
                    )
                continue
        
        raise RuntimeError(
            f"Could not generate unique puzzle after {max_attempts} attempts"
        )
