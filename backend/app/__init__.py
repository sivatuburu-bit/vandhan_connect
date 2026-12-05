
import os

from flask import Flask, jsonify
from flask_cors import CORS
from flask_pymongo import PyMongo
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

load_dotenv()

mongo = PyMongo()
jwt = JWTManager()


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv(
        "SECRET_KEY",
        "development-only-change-me"
    )

    app.config["JWT_SECRET_KEY"] = os.getenv(
        "JWT_SECRET_KEY",
        "development-only-change-me"
    )

    app.config["MONGO_URI"] = os.getenv(
        "MONGO_URI",
        "mongodb://localhost:27017/vandhan_connect"
    )

    app.config["DEBUG"] = os.getenv("FLASK_DEBUG", "0") == "1"

    # Enable frontend communication
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": os.getenv(
                    "FRONTEND_ORIGIN",
                    "http://localhost:5173"
                )
            }
        }
    )

    # Initialize database and JWT
    mongo.init_app(app)
    jwt.init_app(app)

    # Import application routes
    from app.routes.health import health_bp
    from app.routes.products import products_bp
    from app.routes.auth import auth_bp
    from app.routes.admin import admin_bp
    from app.routes.delivery import delivery_bp

    # Register API routes
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(products_bp, url_prefix="/api/products")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(delivery_bp, url_prefix="/api/delivery")

    # Handle invalid routes
    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({
            "success": False,
            "message": "Route not found"
        }), 404

    return app
