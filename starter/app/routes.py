"""
Flask blueprints and route handlers for the Sudoku game API.
"""

from flask import Blueprint, render_template, request, jsonify, current_app
from app.services import GameManager
from app.sudoku import SudokuBoard
from app.exceptions import GameStateException, InvalidPuzzleException

# Create blueprint
game_bp = Blueprint('game', __name__)

# Global game manager (in production, use dependency injection)
game_manager = GameManager()


@game_bp.route('/', methods=['GET'])
def index():
    """
    Serve the main Sudoku game page.
    
    Returns:
        Rendered index.html template
    """
    return render_template('index.html')


@game_bp.route('/api/game/new', methods=['POST'])
def new_game():
    """
    Create a new Sudoku game.
    
    Query Parameters:
        difficulty (str): 'easy', 'medium', or 'hard' (default: 'medium')
    
    Returns:
        JSON with session_id and puzzle data
        
    Status Codes:
        201: Game created successfully
        400: Invalid difficulty level
        500: Failed to generate puzzle
    """
    try:
        difficulty = request.args.get('difficulty', 'medium').lower()
        
        # Validate difficulty
        if difficulty not in current_app.config['DIFFICULTIES']:
            return jsonify({
                'error': 'Invalid difficulty',
                'valid_options': list(current_app.config['DIFFICULTIES'].keys())
            }), 400
        
        clues = current_app.config['DIFFICULTIES'][difficulty]
        session_id, puzzle_data = game_manager.create_session(clues)
        
        return jsonify({
            'session_id': session_id,
            'puzzle': puzzle_data['puzzle'],
            'difficulty': difficulty
        }), 201
        
    except (InvalidPuzzleException, GameStateException) as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Internal server error', 'details': str(e)}), 500


@game_bp.route('/api/game/<session_id>/check', methods=['POST'])
def check_solution(session_id):
    """
    Check if the user's solution is correct.
    
    Args:
        session_id: The game session ID
    
    Request JSON:
        {
            "board": [[1, 2, ..., 9], ...]
        }
    
    Returns:
        JSON with is_solved status and incorrect_cells list
        
    Status Codes:
        200: Check completed (may be correct or incorrect)
        404: Session not found
        400: Invalid request data
    """
    try:
        # Get the session
        session = game_manager.get_session(session_id)
        if not session:
            return jsonify({'error': 'Game session not found'}), 404
        
        # Get board data from request
        data = request.get_json()
        if not data or 'board' not in data:
            return jsonify({'error': 'Missing board data'}), 400
        
        # Create board from user input
        try:
            user_board = SudokuBoard(data['board'])
        except (ValueError, IndexError) as e:
            return jsonify({'error': 'Invalid board format'}), 400
        
        # Check the solution
        is_solved, incorrect_cells = session.check_solution(user_board)
        
        return jsonify({
            'is_solved': is_solved,
            'incorrect_cells': incorrect_cells,
            'message': 'Congratulations!' if is_solved else 'Some cells are incorrect'
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Internal server error', 'details': str(e)}), 500


@game_bp.route('/api/game/<session_id>/hint', methods=['GET'])
def get_hint(session_id):
    """
    Get a hint for the current game (placeholder for future implementation).
    
    Args:
        session_id: The game session ID
    
    Returns:
        JSON with hint data
        
    Status Codes:
        200: Hint provided
        404: Session not found
    """
    session = game_manager.get_session(session_id)
    if not session:
        return jsonify({'error': 'Game session not found'}), 404
    
    # TODO: Implement hint algorithm
    # For now, return a placeholder
    return jsonify({
        'row': -1,
        'col': -1,
        'value': -1,
        'message': 'Hints coming soon!'
    }), 200


@game_bp.route('/api/game/<session_id>', methods=['DELETE'])
def end_game(session_id):
    """
    End the current game session.
    
    Args:
        session_id: The game session ID
    
    Returns:
        JSON confirmation
        
    Status Codes:
        200: Game ended successfully
        404: Session not found
    """
    if game_manager.delete_session(session_id):
        return jsonify({'message': 'Game session ended'}), 200
    return jsonify({'error': 'Game session not found'}), 404
