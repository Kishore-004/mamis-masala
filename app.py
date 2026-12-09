
from flask import Flask, jsonify, request, send_from_directory
from database import create_tables, get_db_connection

app = Flask(__name__)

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

        response.headers["Vary"] = "Origin"

    return response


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
# CREATE NEW ORDER
# =====================================

@app.route(
    "/api/orders",
    methods=["POST", "OPTIONS"]
)
def create_order():

    # Handle browser CORS preflight
    if request.method == "OPTIONS":
        return "", 204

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

    # Validate all order items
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

            # Calculate price on server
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

    # Save order in database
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
# =====================================

@app.route("/api/orders", methods=["GET"])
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
# ADMIN DASHBOARD
# =====================================

@app.route("/admin", methods=["GET"])
def admin():

    return send_from_directory(".", "admin.html")


# =====================================
# UPDATE ORDER STATUS
# =====================================

@app.route(
    "/api/orders/<int:order_id>/status",
    methods=["PUT", "OPTIONS"]
)
def update_order_status(order_id):

    # Handle browser CORS preflight
    if request.method == "OPTIONS":
        return "", 204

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
