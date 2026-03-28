import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from flask import Flask, jsonify
from flask_cors import CORS
from models import db
from models.course import Course, Prerequisite
from models.plan import Plan
from routes.courses import courses_bp
from routes.plans import plans_bp
from routes.ai_advisor import ai_bp


def create_app():
    app = Flask(__name__)
    CORS(app)

    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///planner.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    app.register_blueprint(courses_bp, url_prefix='/api/courses')
    app.register_blueprint(plans_bp, url_prefix='/api/plans')
    app.register_blueprint(ai_bp, url_prefix='/api/ai-advisor')

    # --- GLOBAL ERROR HANDLERS ---
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({'error': str(e.description)}), 400

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': 'Resource not found'}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({'error': 'Method not allowed'}), 405

    @app.errorhandler(500)
    def internal_error(e):
        logger.error("Internal server error: %s", e)
        return jsonify({'error': 'Internal server error'}), 500

    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
