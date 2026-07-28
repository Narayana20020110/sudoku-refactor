"""
Tests for the Sudoku logic functions.
"""

import pytest
import sudoku_logic


class TestBoardCreation:
    """Test cases for board creation functions."""

    def test_create_empty_board(self):
        """Test that create_empty_board returns a 9x9 grid of zeros."""
        board = sudoku_logic.create_empty_board()
        
        assert len(board) == 9
        assert all(len(row) == 9 for row in board)
        assert all(cell == 0 for row in board for cell in row)

    def test_create_empty_board_is_mutable(self):
        """Test that empty board is mutable."""
        board = sudoku_logic.create_empty_board()
        board[0][0] = 5
        assert board[0][0] == 5

    def test_create_empty_board_independence(self):
        """Test that creating multiple boards produces independent instances."""
        board1 = sudoku_logic.create_empty_board()
        board2 = sudoku_logic.create_empty_board()
        
        board1[0][0] = 5
        assert board2[0][0] == 0


class TestDeepCopy:
    """Test cases for deep copy function."""

    def test_deep_copy_creates_independent_copy(self):
        """Test that deep_copy creates an independent copy."""
        original = sudoku_logic.create_empty_board()
        original[0][0] = 5
        
        copy = sudoku_logic.deep_copy(original)
        copy[0][0] = 9
        
        # Original should be unchanged
        assert original[0][0] == 5
        assert copy[0][0] == 9

    def test_deep_copy_with_complex_values(self):
        """Test deep copy with a populated board."""
        board = sudoku_logic.create_empty_board()
        for i in range(9):
            board[i][i] = i + 1
        
        copy = sudoku_logic.deep_copy(board)
        
        # Verify copy has same values
        for i in range(9):
            assert copy[i][i] == i + 1
        
        # Verify independence
        copy[0][0] = 99
        assert board[0][0] == 1


class TestIsSafe:
    """Test cases for the is_safe validation function."""

    def test_is_safe_empty_board(self):
        """Test that any number is safe on an empty board."""
        board = sudoku_logic.create_empty_board()
        
        for num in range(1, 10):
            assert sudoku_logic.is_safe(board, 0, 0, num) is True

    def test_is_safe_duplicate_in_row(self):
        """Test that duplicate in same row is not safe."""
        board = sudoku_logic.create_empty_board()
        board[0][0] = 5
        
        assert sudoku_logic.is_safe(board, 0, 1, 5) is False
        assert sudoku_logic.is_safe(board, 0, 1, 6) is True

    def test_is_safe_duplicate_in_column(self):
        """Test that duplicate in same column is not safe."""
        board = sudoku_logic.create_empty_board()
        board[0][0] = 5
        
        assert sudoku_logic.is_safe(board, 1, 0, 5) is False
        assert sudoku_logic.is_safe(board, 1, 0, 6) is True

    def test_is_safe_duplicate_in_3x3_box(self):
        """Test that duplicate in same 3x3 box is not safe."""
        board = sudoku_logic.create_empty_board()
        board[0][0] = 5
        
        # Same 3x3 box (0,1), (1,0), (1,1), (1,2), (2,0), (2,1), (2,2)
        assert sudoku_logic.is_safe(board, 1, 1, 5) is False
        assert sudoku_logic.is_safe(board, 1, 1, 6) is True

    def test_is_safe_valid_numbers(self):
        """Test that valid numbers are detected as safe."""
        board = sudoku_logic.create_empty_board()
        board[0][0] = 1
        board[1][1] = 2
        board[2][2] = 3
        
        # Position that doesn't conflict
        assert sudoku_logic.is_safe(board, 3, 3, 1) is True


class TestFillBoard:
    """Test cases for the fill_board function."""

    def test_fill_board_completes_empty_board(self):
        """Test that fill_board completes an empty 9x9 board."""
        board = sudoku_logic.create_empty_board()
        result = sudoku_logic.fill_board(board)
        
        assert result is True
        # Verify no empty cells remain
        assert all(cell != 0 for row in board for cell in row)

    def test_fill_board_returns_9x9(self):
        """Test that filled board maintains 9x9 structure."""
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        
        assert len(board) == 9
        assert all(len(row) == 9 for row in board)

    def test_fill_board_respects_valid_numbers(self):
        """Test that filled board only contains valid numbers (1-9)."""
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        
        for row in board:
            for cell in row:
                assert 1 <= cell <= 9

    def test_fill_board_valid_sudoku(self):
        """Test that filled board creates a valid Sudoku solution."""
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        
        # Check rows
        for row in board:
            assert len(set(row)) == 9
            assert set(row) == set(range(1, 10))
        
        # Check columns
        for col in range(9):
            column = [board[row][col] for row in range(9)]
            assert len(set(column)) == 9
            assert set(column) == set(range(1, 10))
        
        # Check 3x3 boxes
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                box = []
                for i in range(3):
                    for j in range(3):
                        box.append(board[box_row + i][box_col + j])
                assert len(set(box)) == 9
                assert set(box) == set(range(1, 10))


class TestRemoveCells:
    """Test cases for the remove_cells function."""

    def test_remove_cells_reduces_clues(self):
        """Test that remove_cells reduces the number of clues."""
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        
        clues_before = sum(1 for row in board for cell in row if cell != 0)
        
        sudoku_logic.remove_cells(board, 35)
        
        clues_after = sum(1 for row in board for cell in row if cell != 0)
        assert clues_after == 35

    def test_remove_cells_leaves_valid_cells(self):
        """Test that remove_cells only removes clues, leaves others intact."""
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        original_board = sudoku_logic.deep_copy(board)
        
        sudoku_logic.remove_cells(board, 35)
        
        # Check that remaining cells are the same
        for i in range(9):
            for j in range(9):
                if board[i][j] != 0:
                    assert board[i][j] == original_board[i][j]

    def test_remove_cells_exactly_35_clues(self):
        """Test that remove_cells leaves exactly 35 clues for default."""
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        
        sudoku_logic.remove_cells(board, 35)
        
        clue_count = sum(1 for row in board for cell in row if cell != 0)
        assert clue_count == 35


class TestGeneratePuzzle:
    """Test cases for the generate_puzzle function."""

    def test_generate_puzzle_returns_tuple(self):
        """Test that generate_puzzle returns a tuple."""
        result = sudoku_logic.generate_puzzle()
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_generate_puzzle_returns_valid_puzzle(self):
        """Test that generate_puzzle returns valid puzzle and solution."""
        puzzle, solution = sudoku_logic.generate_puzzle()
        
        # Both should be 9x9
        assert len(puzzle) == 9 and all(len(row) == 9 for row in puzzle)
        assert len(solution) == 9 and all(len(row) == 9 for row in solution)

    def test_generate_puzzle_default_clues(self):
        """Test that default clue count is 35."""
        puzzle, solution = sudoku_logic.generate_puzzle()
        
        clue_count = sum(1 for row in puzzle for cell in row if cell != 0)
        assert clue_count == 35

    def test_generate_puzzle_custom_clues(self):
        """Test that custom clue counts work."""
        for clues in [20, 30, 40, 50]:
            puzzle, solution = sudoku_logic.generate_puzzle(clues)
            clue_count = sum(1 for row in puzzle for cell in row if cell != 0)
            assert clue_count == clues

    def test_generate_puzzle_solution_is_filled(self):
        """Test that solution is a completely filled board."""
        puzzle, solution = sudoku_logic.generate_puzzle()
        
        # Solution should have no empty cells
        assert all(cell != 0 for row in solution for cell in row)

    def test_generate_puzzle_puzzle_subset_of_solution(self):
        """Test that puzzle is a subset of solution (same clues in same positions)."""
        puzzle, solution = sudoku_logic.generate_puzzle()
        
        for i in range(9):
            for j in range(9):
                if puzzle[i][j] != 0:
                    # Non-zero puzzle cells must match solution
                    assert puzzle[i][j] == solution[i][j]

    def test_generate_puzzle_independence(self):
        """Test that multiple puzzles are independent."""
        puzzle1, solution1 = sudoku_logic.generate_puzzle()
        puzzle2, solution2 = sudoku_logic.generate_puzzle()
        
        # Puzzles should not be identical (very unlikely to be the same)
        assert puzzle1 != puzzle2

    def test_generate_puzzle_solution_is_valid(self):
        """Test that the solution is a valid Sudoku board."""
        puzzle, solution = sudoku_logic.generate_puzzle()
        
        # Check rows
        for row in solution:
            assert len(set(row)) == 9
            assert set(row) == set(range(1, 10))
        
        # Check columns
        for col in range(9):
            column = [solution[row][col] for row in range(9)]
            assert len(set(column)) == 9
        
        # Check 3x3 boxes
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                box = []
                for i in range(3):
                    for j in range(3):
                        box.append(solution[box_row + i][box_col + j])
                assert len(set(box)) == 9


class TestConstants:
    """Test cases for module constants."""

    def test_size_constant(self):
        """Test that SIZE constant is 9."""
        assert sudoku_logic.SIZE == 9

    def test_empty_constant(self):
        """Test that EMPTY constant is 0."""
        assert sudoku_logic.EMPTY == 0
