"""
Flask Application for UML Diagram Generator
Main entry point for the web application.
"""

from flask import Flask, send_from_directory
from flask_cors import CORS
import os
import sys
import logging
from dotenv import load_dotenv

# Load environment variables from .env (backend dir or project root)
_backend_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_backend_dir)
load_dotenv(os.path.join(_backend_dir, ".env"))
load_dotenv(os.path.join(_project_root, ".env"))

# Add backend directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from controllers.diagram_controller import diagram_bp

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(name)s] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


def create_app():
    """Factory function to create the Flask app."""
    app = Flask(__name__)
    CORS(app)

    # Register blueprints
    app.register_blueprint(diagram_bp)

    # Serve frontend
    @app.route('/')
    def index():
        """Serve the main HTML page."""
        return send_from_directory('../frontend', 'index.html')

    @app.route('/<path:path>')
    def serve_static(path):
        """Serve static files from frontend directory."""
        return send_from_directory('../frontend', path)

    return app


app = create_app()


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print("=" * 60)
    print("UML Diagram Generator - Starting Server")
    print("=" * 60)
    print(f"\nOpen your browser and navigate to:")
    print(f"  http://localhost:{port}")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60)

    app.run(debug=True, host='0.0.0.0', port=port)
