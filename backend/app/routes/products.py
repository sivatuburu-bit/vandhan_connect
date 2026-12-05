
from datetime import datetime, timezone

from flask import Blueprint, jsonify, request
from bson import ObjectId
from flask_jwt_extended import jwt_required, get_jwt_identity

from app import mongo

products_bp = Blueprint("products", __name__)


def serialize_product(product):
    product["_id"] = str(product["_id"])
    return product


@products_bp.get("")
def list_products():
    products = list(
        mongo.db.products.find(
            {"status": "active"}
        ).sort("created_at", -1).limit(50)
    )

    return jsonify({
        "success": True,
        "items": [serialize_product(p) for p in products]
    })


@products_bp.post("")
@jwt_required()
def create_product():

    # Get logged-in user from JWT
    user_id = get_jwt_identity()

    user = mongo.db.users.find_one({
        "_id": ObjectId(user_id)
    })

    # Check user account
    if not user or user.get("status") != "active":
        return jsonify({
            "success": False,
            "message": "User not found or inactive."
        }), 403

    # Only sellers can create products
    if user.get("role") != "seller":
        return jsonify({
            "success": False,
            "message": "Only sellers can create products."
        }), 403

    data = request.get_json(silent=True) or {}

    required = ["name", "category", "price"]

    missing = [
        field for field in required
        if data.get(field) in (None, "")
    ]

    if missing:
        return jsonify({
            "success": False,
            "message": "Missing required fields",
            "fields": missing
        }), 400

    try:
        price = float(data["price"])

        if price < 0:
            raise ValueError()

    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Price must be a non-negative number."
        }), 400

    product = {
        "name": str(data["name"]).strip(),
        "category": str(data["category"]).strip(),
        "description": str(data.get("description", "")).strip(),
        "price": price,
        "image_url": str(data.get("image_url", "")).strip(),
        "seller_id": str(user["_id"]),
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    }

    result = mongo.db.products.insert_one(product)

    product["_id"] = str(result.inserted_id)

    return jsonify({
        "success": True,
        "item": product
    }), 201

@products_bp.get("/my")
@jwt_required()
def my_products():

    user_id = get_jwt_identity()

    user = mongo.db.users.find_one({
        "_id": ObjectId(user_id)
    })

    if not user or user.get("status") != "active":
        return jsonify({
            "success": False,
            "message": "User not found or inactive."
        }), 403

    if user.get("role") != "seller":
        return jsonify({
            "success": False,
            "message": "Only sellers can view their products."
        }), 403

    products = list(
        mongo.db.products.find({
            "seller_id": str(user["_id"])
        }).sort("created_at", -1)
    )

    return jsonify({
        "success": True,
        "items": [serialize_product(p) for p in products]
    }), 200