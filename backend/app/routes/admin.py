
from datetime import datetime, timezone
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId

from app import mongo

admin_bp = Blueprint("admin", __name__)


# Admin authorization
@admin_bp.before_request
@jwt_required()
def verify_admin():
    user_id = get_jwt_identity()

    try:
        user = mongo.db.users.find_one({
            "_id": ObjectId(user_id),
            "status": "active"
        })
    except Exception:
        return jsonify({
            "success": False,
            "message": "Invalid user."
        }), 401

    if not user or user.get("role") != "admin":
        return jsonify({
            "success": False,
            "message": "Admin access required."
        }), 403


# Admin Dashboard
@admin_bp.get("/dashboard")
def admin_dashboard():
    total_users = mongo.db.users.count_documents({})
    total_sellers = mongo.db.users.count_documents({"role": "seller"})
    total_customers = mongo.db.users.count_documents({"role": "customer"})
    total_delivery_partners = mongo.db.users.count_documents({
        "role": "delivery_partner"
    })
    total_products = mongo.db.products.count_documents({})

    return jsonify({
        "success": True,
        "message": "Admin dashboard data retrieved successfully.",
        "statistics": {
            "total_users": total_users,
            "total_sellers": total_sellers,
            "total_customers": total_customers,
            "total_delivery_partners": total_delivery_partners,
            "total_products": total_products
        }
    }), 200


# Get All Users
@admin_bp.get("/users")
def get_all_users():
    users = mongo.db.users.find(
        {},
        {"password_hash": 0}
    ).sort("created_at", -1)

    user_list = []

    for user in users:
        user_list.append({
            "id": str(user["_id"]),
            "name": user.get("name", ""),
            "email": user.get("email", ""),
            "role": user.get("role", ""),
            "status": user.get("status", ""),
            "created_at": (
                user["created_at"].isoformat()
                if user.get("created_at")
                else None
            )
        })

    return jsonify({
        "success": True,
        "message": "Users retrieved successfully.",
        "total_users": len(user_list),
        "users": user_list
    }), 200


# Activate or Deactivate User
@admin_bp.patch("/users/<user_id>/status")
def update_user_status(user_id):
    if not ObjectId.is_valid(user_id):
        return jsonify({
            "success": False,
            "message": "Invalid user ID."
        }), 400

    data = request.get_json(silent=True) or {}
    status = data.get("status")

    if status not in ["active", "inactive"]:
        return jsonify({
            "success": False,
            "message": "Status must be active or inactive."
        }), 400

    user = mongo.db.users.find_one({
        "_id": ObjectId(user_id)
    })

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found."
        }), 404

    if user.get("role") == "admin":
        return jsonify({
            "success": False,
            "message": "Admin account cannot be modified here."
        }), 403

    mongo.db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"status": status}}
    )

    return jsonify({
        "success": True,
        "message": f"User {status} successfully."
    }), 200

# Get Pending Sellers
@admin_bp.get("/sellers/pending")
def get_pending_sellers():

    sellers = mongo.db.seller_profiles.find({
        "verification_status": "pending"
    })

    seller_list = []

    for seller in sellers:

        user = mongo.db.users.find_one({
            "_id": seller["user_id"]
        })

        if not user:
            continue

        seller_list.append({
            "seller_id": str(seller["user_id"]),
            "name": user.get("name", ""),
            "email": user.get("email", ""),
            "village": seller.get("village", ""),
            "district": seller.get("district", ""),
            "verification_status": seller.get(
                "verification_status", "pending"
            )
        })

    return jsonify({
        "success": True,
        "total_pending_sellers": len(seller_list),
        "sellers": seller_list
    }), 200
# Approve or Reject Seller
@admin_bp.patch("/sellers/<seller_id>/verification")
def update_seller_verification(seller_id):

    if not ObjectId.is_valid(seller_id):
        return jsonify({
            "success": False,
            "message": "Invalid seller ID."
        }), 400

    data = request.get_json(silent=True) or {}

    status = data.get("verification_status")
    reason = str(data.get("rejection_reason", "")).strip()

    if status not in ["approved", "rejected"]:
        return jsonify({
            "success": False,
            "message": "Status must be approved or rejected."
        }), 400

    if status == "rejected" and not reason:
        return jsonify({
            "success": False,
            "message": "Rejection reason is required."
        }), 400

    seller = mongo.db.seller_profiles.find_one({
        "user_id": ObjectId(seller_id)
    })

    if not seller:
        return jsonify({
            "success": False,
            "message": "Seller profile not found."
        }), 404

    if seller.get("verification_status") != "pending":
        return jsonify({
            "success": False,
            "message": "Seller has already been reviewed."
        }), 409

    update_data = {
        "verification_status": status,
        "reviewed_at": datetime.now(timezone.utc),
        "reviewed_by": ObjectId(get_jwt_identity())
    }

    if status == "rejected":
        update_data["rejection_reason"] = reason

    mongo.db.seller_profiles.update_one(
        {"user_id": ObjectId(seller_id)},
        {"$set": update_data}
    )

    return jsonify({
        "success": True,
        "message": f"Seller {status} successfully."
    }), 200
# Get Pending Products
@admin_bp.get("/products/pending")
def get_pending_products():

    products = mongo.db.products.find({
        "status": "pending"
    }).sort("created_at", -1)

    product_list = []

    for product in products:

        product_list.append({
            "product_id": str(product["_id"]),
            "name": product.get("name", ""),
            "category": product.get("category", ""),
            "description": product.get("description", ""),
            "price": product.get("price", 0),
            "seller_id": product.get("seller_id", ""),
            "status": product.get("status", "pending")
        })

    return jsonify({
        "success": True,
        "total_pending_products": len(product_list),
        "products": product_list
    }), 200

# Approve or Reject Product
@admin_bp.patch("/products/<product_id>/approval")
def update_product_approval(product_id):

    if not ObjectId.is_valid(product_id):
        return jsonify({
            "success": False,
            "message": "Invalid product ID."
        }), 400

    data = request.get_json(silent=True) or {}

    status = data.get("status")
    reason = str(data.get("rejection_reason", "")).strip()

    if status not in ["active", "rejected"]:
        return jsonify({
            "success": False,
            "message": "Status must be active or rejected."
        }), 400

    if status == "rejected" and not reason:
        return jsonify({
            "success": False,
            "message": "Rejection reason is required."
        }), 400

    product = mongo.db.products.find_one({
        "_id": ObjectId(product_id)
    })

    if not product:
        return jsonify({
            "success": False,
            "message": "Product not found."
        }), 404

    if product.get("status") != "pending":
        return jsonify({
            "success": False,
            "message": "Product has already been reviewed."
        }), 409

    update_data = {
        "status": status,
        "reviewed_at": datetime.now(timezone.utc),
        "reviewed_by": ObjectId(get_jwt_identity())
    }

    if status == "rejected":
        update_data["rejection_reason"] = reason

    mongo.db.products.update_one(
        {"_id": ObjectId(product_id)},
        {"$set": update_data}
    )

    return jsonify({
        "success": True,
        "message": f"Product {status} successfully."
    }), 200
