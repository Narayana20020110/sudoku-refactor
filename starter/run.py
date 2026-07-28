"""
Entry point for running the Sudoku Flask application.
"""

import os
from app import create_app
from app.config import DevelopmentConfig, ProductionConfig, TestingConfig


def get_config():
    """
    Get the appropriate configuration based on environment.
    
    Returns:
        Configuration class
    """
    env = os.environ.get('FLASK_ENV', 'development')
    
    if env == 'production':
        return ProductionConfig
    elif env == 'testing':
        return TestingConfig
    else:
        return DevelopmentConfig


if __name__ == '__main__':
    app = create_app(get_config())
    app.run(debug=app.config['DEBUG'], host='127.0.0.1', port=5000)
