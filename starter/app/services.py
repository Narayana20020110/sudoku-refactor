"""
Game service layer for managing game state and business logic.
"""

from typing import Optional, Dict, List, Tuple
from app.sudoku import SudokuBoard, PuzzleGenerator
from app.exceptions import GameStateException


class GameSession:
    """
    Represents a single game session.
    
    Manages puzzle, solution, and game state for a player.
    """
    
    def __init__(self, puzzle: SudokuBoard, solution: SudokuBoard):
        """
        Initialize a game session.
        
        Args:
            puzzle: The puzzle board with clues
            solution: The solution board (hidden from player)
        """
        self.puzzle = puzzle
        self.solution = solution
        self.user_board = puzzle.copy()
    
    def check_solution(self, user_board: SudokuBoard) -> Tuple[bool, List[List[int]]]:
        """
        Check if user solution is correct.
        
        Args:
            user_board: The user's completed board
            
        Returns:
            Tuple of (is_solved: bool, incorrect_cells: List[List[int]])
        """
        incorrect_cells = user_board.find_incorrect_cells(self.solution)
        is_solved = len(incorrect_cells) == 0
        return is_solved, incorrect_cells
    
    def to_dict(self) -> Dict:
        """
        Serialize session state to dictionary.
        
        Returns:
            Dictionary representation of puzzle board
        """
        return {'puzzle': self.puzzle.to_list()}


class GameManager:
    """
    Manages game sessions with in-memory storage.
    
    In production, this should be replaced with a database/cache layer
    (Redis, PostgreSQL, etc.)
    """
    
    def __init__(self):
        """Initialize the game manager."""
        self._sessions: Dict[str, GameSession] = {}
        self._session_counter = 0
    
    def create_session(self, clues: int = 35) -> Tuple[str, Dict]:
        """
        Create a new game session.
        
        Args:
            clues: Number of clues for the puzzle
            
        Returns:
            Tuple of (session_id, puzzle_data)
            
        Raises:
            InvalidPuzzleException: If puzzle generation fails
        """
        try:
            puzzle, solution = PuzzleGenerator.generate(clues)
        except ValueError as e:
            raise GameStateException(f"Invalid puzzle configuration: {str(e)}")
        
        session = GameSession(puzzle, solution)
        session_id = f"session_{self._session_counter}"
        self._session_counter += 1
        
        self._sessions[session_id] = session
        return session_id, session.to_dict()
    
    def get_session(self, session_id: str) -> Optional[GameSession]:
        """
        Retrieve an existing game session.
        
        Args:
            session_id: The session ID
            
        Returns:
            GameSession if found, None otherwise
        """
        return self._sessions.get(session_id)
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a game session.
        
        Args:
            session_id: The session ID
            
        Returns:
            True if session was deleted, False if not found
        """
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False
    
    def get_all_sessions(self) -> List[str]:
        """Get list of all active session IDs."""
        return list(self._sessions.keys())
