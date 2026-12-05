
from datetime import datetime, timezone

from flask import Blueprint, jsonify, request
from bson import ObjectId
from flask_jwt_extended import jwt_required, get_jwt_identity

from app import mongo

products_bp = Blueprint("products", __name__)


# Convert MongoDB values into JSON-compatible values
def serialize_value(value):

    if isinstance(value, ObjectId):
        return str(value)

    if isinstance(value, datetime):
        return value.isoformat()

    if isinstance(value, dict):
        return {
            key: serialize_value(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            serialize_value(item)
            for item in value
        ]

    return value


# Serialize MongoDB Product
def serialize_product(product):
    return serialize_value(product)
# Get All Approved Products
@products_bp.get("")
def list_products():

    products = list(
        mongo.db.products.find({
            "status": "active"
        }).sort("created_at", -1).limit(50)
    )

    return jsonify({
        "success": True,
        "total_products": len(products),
        "items": [serialize_product(p) for p in products]
    }), 200


# Create Product (Verified Sellers Only)
@products_bp.post("")
@jwt_required()
def create_product():

    user_id = get_jwt_identity()

    # Find logged-in user
    user = mongo.db.users.find_one({
        "_id": ObjectId(user_id)
    })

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

    # Check seller verification
    seller_profile = mongo.db.seller_profiles.find_one({
        "user_id": ObjectId(user_id)
    })

    if (
        not seller_profile
        or seller_profile.get("verification_status") != "approved"
    ):
        return jsonify({
            "success": False,
            "message": "Seller verification is pending or rejected."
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
            "message": "Missing required fields.",
            "fields": missing
        }), 400

    name = str(data["name"]).strip()
    category = str(data["category"]).strip()

    if not name or not category:
        return jsonify({
            "success": False,
            "message": "Product name and category cannot be empty."
        }), 400

    if len(name) > 120 or len(category) > 80:
        return jsonify({
            "success": False,
            "message": "Product name or category is too long."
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
        "name": name,
        "category": category,
        "description": str(data.get("description", "")).strip(),
        "price": price,
        "image_url": str(data.get("image_url", "")).strip(),
        "seller_id": str(user["_id"]),
        "status": "pending",
        "created_at": datetime.now(timezone.utc)
    }

    result = mongo.db.products.insert_one(product)

    product["_id"] = str(result.inserted_id)
    product["created_at"] = product["created_at"].isoformat()

    return jsonify({
        "success": True,
        "message": "Product submitted for admin approval.",
        "item": product
    }), 201


# Get Seller's Own Products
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
        "total_products": len(products),
        "items": [serialize_product(p) for p in products]
    }), 200
