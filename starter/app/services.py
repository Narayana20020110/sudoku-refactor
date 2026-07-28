"""
Game service layer for managing game state and business logic.
"""

from typing import Optional, Dict, List, Tuple
from app.sudoku import SudokuBoard, PuzzleGenerator
from app.exceptions import GameStateException
from app.config import DifficultyLevel


class GameSession:
    """
    Represents a single game session.
    
    Manages puzzle, solution, and game state for a player.
    """
    
    def __init__(self, puzzle: SudokuBoard, solution: SudokuBoard, difficulty: str = 'medium'):
        """
        Initialize a game session.
        
        Args:
            puzzle: The puzzle board with clues
            solution: The solution board (hidden from player)
            difficulty: The difficulty level (easy, medium, hard, expert)
        """
        self.puzzle = puzzle
        self.solution = solution
        self.difficulty = difficulty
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
        return {
            'puzzle': self.puzzle.to_list(),
            'difficulty': self.difficulty,
            'clues': sum(1 for row in self.puzzle.board for cell in row if cell != 0)
        }


class GameManager:
    """
    Manages game sessions with in-memory storage.
    
    In production, this should be replaced with a database/cache layer
    (Redis, PostgreSQL, etc.)
    """
    
    # Difficulty levels and their clue counts
    DIFFICULTY_LEVELS = {
        'easy': 50,      # ~38% empty cells - Great for beginners
        'medium': 35,    # ~57% empty cells - Standard difficulty
        'hard': 20,      # ~75% empty cells - Challenging
        'expert': 17,    # ~79% empty cells - Mathematically minimal
    }
    
    def __init__(self):
        """Initialize the game manager."""
        self._sessions: Dict[str, GameSession] = {}
        self._session_counter = 0
    
    def create_session(self, difficulty: str = 'medium') -> Tuple[str, Dict]:
        """
        Create a new game session with specified difficulty.
        
        Args:
            difficulty: 'easy', 'medium', 'hard', or 'expert'
            
        Returns:
            Tuple of (session_id, puzzle_data)
            
        Raises:
            GameStateException: If difficulty is invalid or puzzle generation fails
        """
        # Validate and normalize difficulty
        difficulty_lower = difficulty.lower()
        
        if difficulty_lower not in self.DIFFICULTY_LEVELS:
            raise GameStateException(
                f"Invalid difficulty '{difficulty}'. "
                f"Must be one of: {list(self.DIFFICULTY_LEVELS.keys())}"
            )
        
        try:
            clues = self.DIFFICULTY_LEVELS[difficulty_lower]
            puzzle, solution = PuzzleGenerator.generate(clues, verify_unique=True)
        except ValueError as e:
            raise GameStateException(f"Invalid puzzle configuration: {str(e)}")
        except Exception as e:
            raise GameStateException(f"Failed to generate puzzle: {str(e)}")
        
        session = GameSession(puzzle, solution, difficulty=difficulty_lower)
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
    
    def get_difficulty_info(self) -> Dict[str, Dict]:
        """
        Get detailed information about available difficulty levels.
        
        Returns:
            Dictionary with difficulty info including clues, empty cells, and descriptions
        """
        difficulties = {
            'easy': {
                'clues': 50,
                'empty_cells': 31,
                'empty_percentage': 38.3,
                'description': 'Perfect for beginners. Lots of given numbers to work with.',
                'estimated_time': '10-15 minutes',
                'difficulty_score': 1,
                'techniques_required': ['Basic elimination', 'Naked singles']
            },
            'medium': {
                'clues': 35,
                'empty_cells': 46,
                'empty_percentage': 56.8,
                'description': 'Standard difficulty. Good balance between challenge and solvability.',
                'estimated_time': '20-30 minutes',
                'difficulty_score': 2,
                'techniques_required': ['Basic elimination', 'Hidden singles', 'Pointing pairs']
            },
            'hard': {
                'clues': 20,
                'empty_cells': 61,
                'empty_percentage': 75.3,
                'description': 'Very challenging. Requires advanced solving techniques.',
                'estimated_time': '45-90 minutes',
                'difficulty_score': 3,
                'techniques_required': [
                    'X-Wing', 'Swordfish', 'Box/line reduction',
                    'Naked pairs/triples', 'Hidden pairs/triples'
                ]
            },
            'expert': {
                'clues': 17,
                'empty_cells': 64,
                'empty_percentage': 79.0,
                'description': 'Expert only. Minimum number of clues for unique solution.',
                'estimated_time': '120+ minutes',
                'difficulty_score': 4,
                'techniques_required': [
                    'Advanced chain techniques', 'Coloring', 'Forcing chains',
                    'BUG (Broken Uncompleted Grid)', 'Uniqueness techniques'
                ]
            }
        }
        return difficulties
