"""
Pytest configuration and fixtures for the Sudoku Flask application.
"""

import pytest
from app import app as flask_app
from app import CURRENT


@pytest.fixture
def app():
    """Create and configure a test instance of the app."""
    flask_app.config['TESTING'] = True
    return flask_app


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test runner for the app's CLI commands."""
    return app.test_cli_runner()


@pytest.fixture(autouse=True)
def reset_current_game():
    """Reset the CURRENT game state before each test."""
    CURRENT['puzzle'] = None
    CURRENT['solution'] = None
    yield
    # Cleanup after test
    CURRENT['puzzle'] = None
    CURRENT['solution'] = None
