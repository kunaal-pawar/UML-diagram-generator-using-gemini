"""
Diagram Controller — Flask Blueprint handling all API routes.
"""

import traceback
from flask import Blueprint, request, jsonify

from services.diagram_service import DiagramService
from utils.input_validation import validate_requirement_text

diagram_bp = Blueprint('diagrams', __name__)

# Initialize service (singleton-like via module scope)
service = DiagramService()


@diagram_bp.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'ok',
        'message': 'UML Diagram Generator API is running',
    })


@diagram_bp.route('/api/generate', methods=['POST'])
def generate_uml():
    """
    Generate UML diagrams from requirement text.

    Expected JSON payload:
    {
        "text": "requirement text here"
    }
    OR
    {
        "file_content": "content from uploaded file"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        text = data.get('text', '')
        file_content = data.get('file_content', '')
        api_key = data.get('api_key', '')

        # Use either text or file_content
        requirement_text = text or file_content

        if not requirement_text or not requirement_text.strip():
            return jsonify({'error': 'No requirement text provided'}), 400

        ok, msg = validate_requirement_text(requirement_text)
        if not ok:
            return jsonify({'success': False, 'error': msg}), 400

        # Process through service
        result = service.process(requirement_text, api_key=api_key)

        return jsonify(result)

    except Exception as e:
        print(f"Server Error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@diagram_bp.route('/api/diagrams', methods=['GET'])
def get_diagram_list():
    """Get list of available diagram types."""
    return jsonify({'diagram_types': service.get_diagram_types()})


@diagram_bp.route('/api/example', methods=['GET'])
def get_example():
    """Get example requirement text."""
    return jsonify({'example': service.get_example_text()})
