
import re
from datetime import datetime, timezone

import bcrypt
from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import mongo
from bson import ObjectId

auth_bp = Blueprint("auth", __name__)

ALLOWED_ROLES = {"seller", "customer", "delivery_partner"}


@auth_bp.get("/status")
def auth_status():
    return jsonify({
        "success": True,
        "message": "Authentication module is ready."
    })


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")
    role = str(data.get("role", "customer")).strip().lower()

    if not name or not email or not password:
        return jsonify({
            "success": False,
            "message": "Name, email and password are required."
        }), 400

    if len(name) < 2 or len(name) > 80:
        return jsonify({
            "success": False,
            "message": "Name must contain 2 to 80 characters."
        }), 400

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({
            "success": False,
            "message": "Enter a valid email address."
        }), 400

    if not isinstance(password, str) or len(password) < 8 or len(password) > 72:
        return jsonify({
            "success": False,
            "message": "Password must contain 8 to 72 characters."
        }), 400

    if role not in ALLOWED_ROLES:
        return jsonify({
            "success": False,
            "message": "Invalid role."
        }), 400

    if mongo.db.users.find_one({"email": email}):
        return jsonify({
            "success": False,
            "message": "Email is already registered."
        }), 409

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    user = {
        "name": name,
        "email": email,
        "password_hash": password_hash,
        "role": role,
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    }

    result = mongo.db.users.insert_one(user)

    return jsonify({
        "success": True,
        "message": "Registration successful.",
        "user": {
            "id": str(result.inserted_id),
            "name": name,
            "email": email,
            "role": role
        }
    }), 201

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not email or not isinstance(password, str) or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required."
        }), 400

    user = mongo.db.users.find_one({"email": email})

    if not user:
        return jsonify({
            "success": False,
            "message": "Invalid email or password."
        }), 401

    if user.get("status") != "active":
        return jsonify({
            "success": False,
            "message": "Account is not active."
        }), 403

    if not bcrypt.checkpw(
        password.encode("utf-8"),
        user["password_hash"]
    ):
        return jsonify({
            "success": False,
            "message": "Invalid email or password."
        }), 401

    access_token = create_access_token(
        identity=str(user["_id"]),
        additional_claims={"role": user["role"]}
    )

    return jsonify({
        "success": True,
        "message": "Login successful.",
        "access_token": access_token,
        "user": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    }), 200


@auth_bp.get("/me")
@jwt_required()
def get_current_user():
    user_id = get_jwt_identity()

    user = mongo.db.users.find_one({
        "_id": ObjectId(user_id)
    })

    if not user or user.get("status") != "active":
        return jsonify({
            "success": False,
            "message": "User not found or inactive."
        }), 404

    return jsonify({
        "success": True,
        "user": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    }), 200

