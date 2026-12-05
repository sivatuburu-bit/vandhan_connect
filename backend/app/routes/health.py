from flask import Blueprint, jsonify, current_app
from pymongo.errors import PyMongoError
from app import mongo

health_bp = Blueprint("health", __name__)

@health_bp.get("/health")
def health():
    try:
        mongo.db.command("ping")
        database = "connected"
    except PyMongoError:
        database = "unavailable"
    return jsonify({
        "success": True,
        "application": "Vandhan Connect API",
        "database": database,
        "message": "Development health check; not a production readiness check."
    }), 200
