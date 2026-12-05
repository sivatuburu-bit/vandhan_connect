
import re
from datetime import datetime, timezone

import bcrypt
from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from bson import ObjectId

from app import mongo


auth_bp = Blueprint("auth", __name__)

ALLOWED_ROLES = {"seller", "customer", "delivery_partner"}


# Authentication Status
@auth_bp.get("/status")
def auth_status():
    return jsonify({
        "success": True,
        "message": "Authentication module is ready."
    }), 200


# User Registration
@auth_bp.post("/register")
def register():

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")
    role = str(data.get("role", "customer")).strip().lower()

    # Validate required fields
    if not name or not email or not password:
        return jsonify({
            "success": False,
            "message": "Name, email and password are required."
        }), 400

    # Validate name
    if len(name) < 2 or len(name) > 80:
        return jsonify({
            "success": False,
            "message": "Name must contain 2 to 80 characters."
        }), 400

    # Validate email
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({
            "success": False,
            "message": "Enter a valid email address."
        }), 400

    # Validate password
    if (
        not isinstance(password, str)
        or len(password) < 8
        or len(password) > 72
    ):
        return jsonify({
            "success": False,
            "message": "Password must contain 8 to 72 characters."
        }), 400

    # Validate role
    if role not in ALLOWED_ROLES:
        return jsonify({
            "success": False,
            "message": "Invalid role."
        }), 400

    # Check existing email
    if mongo.db.users.find_one({"email": email}):
        return jsonify({
            "success": False,
            "message": "Email is already registered."
        }), 409

    # Hash password
    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    # Create user document
    user = {
        "name": name,
        "email": email,
        "password_hash": password_hash,
        "role": role,
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    }

    # Save user
    result = mongo.db.users.insert_one(user)

    # Create seller profile for verification
    if role == "seller":

        seller_profile = {
            "user_id": result.inserted_id,
            "display_name": name,
            "village": str(data.get("village", "")).strip(),
            "district": str(data.get("district", "")).strip(),
            "verification_status": "pending",
            "payout_profile_reference": None,
            "created_at": datetime.now(timezone.utc)
        }

        mongo.db.seller_profiles.insert_one(seller_profile)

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


# User Login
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


# Get Current Logged-in User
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
