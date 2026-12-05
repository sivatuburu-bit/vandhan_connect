
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId

from app import mongo


delivery_bp = Blueprint("delivery", __name__)


# Delivery Module Status
@delivery_bp.get("/status")
def delivery_status():
    return jsonify({
        "success": True,
        "message": "Delivery module is ready."
    }), 200


# Delivery Partner Dashboard
@delivery_bp.get("/dashboard")
@jwt_required()
def delivery_dashboard():

    user_id = get_jwt_identity()

    # Validate MongoDB ObjectId
    if not ObjectId.is_valid(user_id):
        return jsonify({
            "success": False,
            "message": "Invalid user ID."
        }), 400

    user = mongo.db.users.find_one({
        "_id": ObjectId(user_id)
    })

    # Check user account
    if not user or user.get("status") != "active":
        return jsonify({
            "success": False,
            "message": "User not found or inactive."
        }), 403

    # Check delivery partner role
    if user.get("role") != "delivery_partner":
        return jsonify({
            "success": False,
            "message": "Access denied. Delivery partners only."
        }), 403

    return jsonify({
        "success": True,
        "message": "Delivery Partner Dashboard loaded successfully.",
        "partner": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        },
        "delivery_summary": {
            "total_assigned": 0,
            "pending": 0,
            "completed": 0
        },
        "note": "Delivery statistics will be connected with the Orders module."
    }), 200
