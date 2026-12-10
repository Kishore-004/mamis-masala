
import os
import hmac
from functools import wraps
from datetime import timedelta

from flask import (
    Flask,
    jsonify,
    request,
    send_from_directory,
    session
)

from database import create_tables, get_db_connection


# =====================================
# FLASK APPLICATION
# =====================================

app = Flask(__name__)

# Configure secret key through environment variables.
# Never use the fallback key in production.
app.secret_key = os.environ.get("SECRET_KEY")

if not app.secret_key:
    if os.environ.get("RENDER"):
        raise RuntimeError("SECRET_KEY environment variable is missing.")
    app.secret_key = "local-development-key-change-before-deployment"

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=(
        os.environ.get("SESSION_COOKIE_SECURE", "true").lower() == "true"
    ),
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8)
)


# =====================================
# DATABASE INITIALIZATION
# =====================================

create_tables()


# =====================================
# CORS CONFIGURATION
# =====================================

ALLOWED_ORIGINS = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "https://mamis-masala.netlify.app"
]


@app.after_request
def add_cors_headers(response):

    origin = request.headers.get("Origin")

    if origin in ALLOWED_ORIGINS:
        response.headers["Access-Control-Allow-Origin"] = origin

        response.headers["Access-Control-Allow-Methods"] = (
            "GET, POST, PUT, OPTIONS"
        )

        response.headers["Access-Control-Allow-Headers"] = (
            "Content-Type, Authorization"
        )

        response.headers["Access-Control-Max-Age"] = "600"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Vary"] = "Origin"

    return response


# =====================================
# ADMIN AUTHENTICATION
# =====================================

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("admin_logged_in"):
            return jsonify({
                "status": "error",
                "message": "Unauthorized. Please login."
            }), 401

        return function(*args, **kwargs)

    return wrapper


# =====================================
# ADMIN LOGIN
# =====================================

@app.route("/api/admin/login", methods=["POST"])
def admin_login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Invalid request"
        }), 400

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({
            "status": "error",
            "message": "Username and password are required"
        }), 400

    configured_username = os.environ.get("ADMIN_USERNAME")
    configured_password = os.environ.get("ADMIN_PASSWORD")

    if not configured_username or not configured_password:
        app.logger.error("Admin credentials are not configured.")
        return jsonify({
            "status": "error",
            "message": "Admin login is not configured"
        }), 503

    username_valid = hmac.compare_digest(
        username.encode("utf-8"),
        configured_username.encode("utf-8")
    )

    password_valid = hmac.compare_digest(
        password.encode("utf-8"),
        configured_password.encode("utf-8")
    )

    if not (username_valid and password_valid):
        return jsonify({
            "status": "error",
            "message": "Invalid username or password"
        }), 401

    session.clear()
    session["admin_logged_in"] = True
    session.permanent = True

    return jsonify({
        "status": "success",
        "message": "Login successful"
    }), 200


# =====================================
# CHECK ADMIN SESSION
# =====================================

@app.route("/api/admin/session", methods=["GET"])
def check_admin_session():

    return jsonify({
        "authenticated": bool(session.get("admin_logged_in"))
    })


# =====================================
# ADMIN LOGOUT
# =====================================

@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():

    session.clear()

    return jsonify({
        "status": "success",
        "message": "Logged out successfully"
    })


# =====================================
# HOME AND TEST ROUTES
# =====================================

@app.route("/", methods=["GET"])
def home():

    return "Welcome to Mami's Masala Backend!"


@app.route("/test", methods=["GET"])
def test():

    return jsonify({
        "status": "success",
        "message": "Mami's Masala backend is running!"
    })


# =====================================
# PRODUCT PRICES
# =====================================

PRODUCT_PRICES = {

    "Chilli Masala": {
        100: 50,
        500: 225
    },

    "Coriander Masala": {
        100: 30,
        500: 135
    },

    "Garam Masala": {
        100: 25,
        500: 112.50
    },

    "Dhaniya Masala": {
        100: 70,
        500: 315
    },

    "Mutton Masala": {
        100: 50,
        500: 225
    },

    "Chicken Masala": {
        100: 40,
        500: 180
    },

    "Fish Fry Masala": {
        100: 40,
        500: 180
    }
}


# =====================================
# CREATE NEW CUSTOMER ORDER
# =====================================

@app.route("/api/orders", methods=["POST"])
def create_order():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON data"
        }), 400

    required_fields = [
        "customer_name",
        "customer_phone",
        "customer_address",
        "pincode",
        "items"
    ]

    for field in required_fields:

        if field not in data or not data[field]:
            return jsonify({
                "error": f"Missing field: {field}"
            }), 400

    name = data["customer_name"]
    phone = data["customer_phone"]
    address = data["customer_address"]
    pincode = data["pincode"]
    notes = data.get("notes", "")

    if not all(
        isinstance(value, str)
        for value in [name, phone, address, pincode, notes]
    ):
        return jsonify({
            "error": "Customer details must be text"
        }), 400

    name = name.strip()
    phone = phone.strip()
    address = address.strip()
    pincode = pincode.strip()
    notes = notes.strip()

    if not name or not address:
        return jsonify({
            "error": "Name and address cannot be empty"
        }), 400

    if not phone.isdigit() or len(phone) != 10:
        return jsonify({
            "error": "Invalid mobile number"
        }), 400

    if not pincode.isdigit() or len(pincode) != 6:
        return jsonify({
            "error": "Invalid pincode"
        }), 400

    items = data["items"]

    if not isinstance(items, list) or not items:
        return jsonify({
            "error": "At least one item is required"
        }), 400

    prepared_items = []
    total = 0

    # Validate order items and calculate prices on server.
    try:

        for item in items:

            if not isinstance(item, dict):
                return jsonify({
                    "error": "Invalid order item"
                }), 400

            product_name = item["product_name"]
            pack = int(item["pack_size"])
            quantity = int(item["quantity"])

            if product_name not in PRODUCT_PRICES:
                return jsonify({
                    "error": "Invalid product"
                }), 400

            if pack not in PRODUCT_PRICES[product_name]:
                return jsonify({
                    "error": "Invalid pack size"
                }), 400

            if quantity < 1 or quantity > 100:
                return jsonify({
                    "error": "Quantity must be between 1 and 100"
                }), 400

            price = PRODUCT_PRICES[product_name][pack]
            subtotal = price * quantity
            total += subtotal

            prepared_items.append((
                product_name,
                pack,
                quantity,
                price,
                subtotal
            ))

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "Invalid order item details"
        }), 400

    # Save order in database.
    connection = get_db_connection()

    try:

        cursor = connection.execute("""
            INSERT INTO orders (
                customer_name,
                customer_phone,
                customer_address,
                pincode,
                notes,
                total_amount
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name,
            phone,
            address,
            pincode,
            notes,
            total
        ))

        order_id = cursor.lastrowid

        for item in prepared_items:

            connection.execute("""
                INSERT INTO order_items (
                    order_id,
                    product_name,
                    pack_size,
                    quantity,
                    unit_price,
                    subtotal
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (order_id, *item))

        connection.commit()

        return jsonify({
            "status": "success",
            "message": "Order saved successfully",
            "order_id": order_id,
            "total_amount": total
        }), 201

    except Exception:

        connection.rollback()
        app.logger.exception("Order saving failed")

        return jsonify({
            "error": "Could not save order"
        }), 500

    finally:
        connection.close()


# =====================================
# GET ALL ORDERS
# ADMIN LOGIN REQUIRED
# =====================================

@app.route("/api/orders", methods=["GET"])
@admin_required
def get_orders():

    connection = get_db_connection()

    try:

        orders = connection.execute("""
            SELECT *
            FROM orders
            ORDER BY created_at DESC
        """).fetchall()

        result = []

        for order in orders:

            items = connection.execute("""
                SELECT
                    product_name,
                    pack_size,
                    quantity,
                    unit_price,
                    subtotal
                FROM order_items
                WHERE order_id = ?
            """, (order["id"],)).fetchall()

            order_data = dict(order)

            order_data["items"] = [
                dict(item) for item in items
            ]

            result.append(order_data)

        return jsonify(result)

    except Exception:

        app.logger.exception("Could not retrieve orders")

        return jsonify({
            "error": "Could not retrieve orders"
        }), 500

    finally:
        connection.close()


# =====================================
# ADMIN DASHBOARD PAGE
# =====================================

@app.route("/admin", methods=["GET"])
def admin():

    return send_from_directory(".", "admin.html")


# =====================================
# UPDATE ORDER STATUS
# ADMIN LOGIN REQUIRED
# =====================================

@app.route(
    "/api/orders/<int:order_id>/status",
    methods=["PUT"]
)
@admin_required
def update_order_status(order_id):

    data = request.get_json(silent=True) or {}

    new_status = data.get("status")

    allowed_statuses = [
        "New",
        "Confirmed",
        "Packed",
        "Delivered",
        "Cancelled"
    ]

    if new_status not in allowed_statuses:
        return jsonify({
            "error": "Invalid order status"
        }), 400

    connection = get_db_connection()

    try:

        cursor = connection.execute("""
            UPDATE orders
            SET status = ?
            WHERE id = ?
        """, (new_status, order_id))

        if cursor.rowcount == 0:
            return jsonify({
                "error": "Order not found"
            }), 404

        connection.commit()

        return jsonify({
            "status": "success",
            "message": "Order status updated",
            "order_id": order_id,
            "new_status": new_status
        })

    except Exception:

        connection.rollback()
        app.logger.exception("Status update failed")

        return jsonify({
            "error": "Could not update order status"
        }), 500

    finally:
        connection.close()


# =====================================
# RUN FLASK SERVER
# =====================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
