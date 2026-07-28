"""
Tests for the Flask Sudoku application routes.
"""

import pytest
import json
from app import CURRENT


class TestAppRoutes:
    """Test cases for Flask application routes."""

    def test_app_loads_successfully(self, client):
        """Test that the Flask app loads without errors."""
        response = client.get('/')
        assert response.status_code == 200

    def test_index_route_returns_html(self, client):
        """Test that the index route returns HTML content."""
        response = client.get('/')
        assert response.status_code == 200
        # Flask renders the template, so we can verify the response type
        assert response.content_type.startswith('text/html')

    def test_new_game_route_exists(self, client):
        """Test that the /new route exists and responds."""
        response = client.get('/new')
        assert response.status_code == 200

    def test_new_game_returns_json(self, client):
        """Test that /new returns JSON response."""
        response = client.get('/new')
        assert response.status_code == 200
        assert response.json is not None
        data = response.json
        assert 'puzzle' in data

    def test_new_game_generates_puzzle(self, client):
        """Test that /new generates a valid puzzle structure."""
        response = client.get('/new')
        data = response.json
        puzzle = data['puzzle']
        
        # Verify puzzle is a 9x9 grid
        assert len(puzzle) == 9
        assert all(len(row) == 9 for row in puzzle)
        
        # Verify puzzle contains numbers 0-9 (0 represents empty cells)
        for row in puzzle:
            for cell in row:
                assert 0 <= cell <= 9

    def test_new_game_stores_puzzle_in_current(self, client):
        """Test that /new stores puzzle and solution in CURRENT."""
        response = client.get('/new')
        assert response.status_code == 200
        
        # Verify CURRENT is populated
        assert CURRENT['puzzle'] is not None
        assert CURRENT['solution'] is not None

    def test_new_game_with_custom_clues(self, client):
        """Test that /new accepts custom clues parameter."""
        response = client.get('/new?clues=40')
        assert response.status_code == 200
        data = response.json
        assert 'puzzle' in data

    def test_new_game_default_clues(self, client):
        """Test that /new uses default clues (35) if not specified."""
        response = client.get('/new')
        assert response.status_code == 200
        data = response.json
        puzzle = data['puzzle']
        
        # Count non-empty cells (clues)
        clue_count = sum(1 for row in puzzle for cell in row if cell != 0)
        assert clue_count == 35

    def test_check_solution_without_game(self, client):
        """Test that /check returns error when no game is in progress."""
        response = client.post('/check', 
                              data=json.dumps({'board': []}),
                              content_type='application/json')
        assert response.status_code == 400
        assert 'error' in response.json

    def test_check_solution_with_incorrect_board(self, client):
        """Test that /check correctly identifies incorrect cells."""
        # First, generate a new game
        client.get('/new')
        
        # Create an incorrect board (all zeros)
        incorrect_board = [[0 for _ in range(9)] for _ in range(9)]
        
        response = client.post('/check',
                              data=json.dumps({'board': incorrect_board}),
                              content_type='application/json')
        assert response.status_code == 200
        data = response.json
        assert 'incorrect' in data
        # Should have incorrect cells since board is all zeros
        assert len(data['incorrect']) > 0

    def test_check_solution_response_format(self, client):
        """Test that /check returns properly formatted response."""
        # Generate a new game
        client.get('/new')
        
        # Create a test board
        test_board = [[0 for _ in range(9)] for _ in range(9)]
        
        response = client.post('/check',
                              data=json.dumps({'board': test_board}),
                              content_type='application/json')
        assert response.status_code == 200
        data = response.json
        
        # Verify response structure
        assert isinstance(data['incorrect'], list)
        # Each incorrect cell should be a [row, col] pair
        for incorrect_cell in data['incorrect']:
            assert len(incorrect_cell) == 2
            row, col = incorrect_cell
            assert 0 <= row < 9
            assert 0 <= col < 9

    def test_check_solution_accepts_json(self, client):
        """Test that /check properly accepts JSON POST data."""
        client.get('/new')
        
        board = [[1 for _ in range(9)] for _ in range(9)]
        response = client.post('/check',
                              data=json.dumps({'board': board}),
                              content_type='application/json')
        
        assert response.status_code == 200
        assert response.json is not None


class TestAppConfiguration:
    """Test cases for Flask application configuration."""

    def test_app_debug_mode(self, app):
        """Test that app is in test mode."""
        assert app.config['TESTING'] is True

    def test_app_has_required_routes(self, app):
        """Test that app has all required routes."""
        routes = [rule.rule for rule in app.url_map.iter_rules()]
        
        # Flask automatically adds static route
        assert '/' in routes
        assert '/new' in routes
        assert '/check' in routes
