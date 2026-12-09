
// =====================================
// MAMI'S MASALA - SHOPPING CART
// =====================================

// Live Flask backend address
const API_URL = "https://mamis-masala.onrender.com/api/orders";

// WhatsApp business number
const WHATSAPP_NUMBER = "916380125796";


// 1. PRODUCT DETAILS AND PRICES

const products = [
    {
        id: 1,
        name: "Chilli Masala",
        price100: 50,
        price500: 225,
        image: "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=500"
    },
    {
        id: 2,
        name: "Coriander Masala",
        price100: 30,
        price500: 135,
        image: "https://images.unsplash.com/photo-1532336414038-cf19250c5757?w=500"
    },
    {
        id: 3,
        name: "Garam Masala",
        price100: 25,
        price500: 112.50,
        image: "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=500"
    },
    {
        id: 4,
        name: "Dhaniya Masala",
        price100: 70,
        price500: 315,
        image: "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=500"
    },
    {
        id: 5,
        name: "Mutton Masala",
        price100: 50,
        price500: 225,
        image: "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=500"
    },
    {
        id: 6,
        name: "Chicken Masala",
        price100: 40,
        price500: 180,
        image: "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=500"
    },
    {
        id: 7,
        name: "Fish Fry Masala",
        price100: 40,
        price500: 180,
        image: "https://images.unsplash.com/photo-1510130387422-82bed34b37e9?w=500"
    }
];


// 2. SHOPPING CART

let cart = [];


// 3. FORMAT PRICE

function formatPrice(price) {
    return "₹" + Number(price).toFixed(2).replace(/\.00$/, "");
}


// 4. CREATE CART SECTION

const productList = document.getElementById("product-list");

const cartSection = document.createElement("div");

cartSection.id = "shopping-cart";
cartSection.className = "cart-section mb-5";

cartSection.innerHTML = `
    <div class="cart-box">

        <h3>🛒 Your Shopping Cart</h3>

        <p id="cart-count">Your cart is empty.</p>

        <div id="cart-items"></div>

        <h4 id="cart-total">Total: ₹0</h4>

        <hr>

        <h3>📦 Customer Details</h3>

        <label>Customer Name *</label>
        <input type="text"
               id="customer-name"
               class="form-control mb-3"
               placeholder="Enter your name">

        <label>Mobile Number *</label>
        <input type="tel"
               id="customer-phone"
               class="form-control mb-3"
               placeholder="10-digit mobile number"
               maxlength="10">

        <label>Delivery Address *</label>
        <textarea id="customer-address"
                  class="form-control mb-3"
                  rows="3"
                  placeholder="House number, street, area, city"></textarea>

        <label>Pincode *</label>
        <input type="text"
               id="customer-pincode"
               class="form-control mb-3"
               placeholder="6-digit pincode"
               maxlength="6">

        <label>Delivery Instructions (Optional)</label>
        <textarea id="delivery-notes"
                  class="form-control mb-3"
                  rows="2"
                  placeholder="Special instructions"></textarea>

        <button id="checkout-button"
                class="btn btn-success mt-3"
                onclick="checkout()">
            Confirm Order on WhatsApp
        </button>

        <p class="text-muted mt-2">
            Your order will be saved before WhatsApp opens.
        </p>

    </div>
`;

productList.parentElement.insertBefore(cartSection, productList);


// 5. DISPLAY PRODUCTS

function displayProducts() {

    productList.innerHTML = "";

    products.forEach(product => {

        const card = document.createElement("div");

        card.className = "col-lg-3 col-md-6";

        card.innerHTML = `
            <div class="product-card">

                <img src="${product.image}"
                     alt="${product.name}"
                     class="img-fluid"
                     style="height:180px;width:100%;object-fit:cover;">

                <h5>${product.name}</h5>

                <label class="mt-2">Select Pack Size</label>

                <select class="form-select pack-size mt-2"
                        id="pack-${product.id}"
                        onchange="updatePrice(${product.id})">

                    <option value="100">
                        100g - ${formatPrice(product.price100)}
                    </option>

                    <option value="500">
                        500g - ${formatPrice(product.price500)} (10% OFF)
                    </option>

                </select>

                <p class="price mt-3"
                   id="price-${product.id}">
                    ${formatPrice(product.price100)}
                </p>

                <label>Quantity</label>

                <input type="number"
                       class="form-control mt-2"
                       id="quantity-${product.id}"
                       value="1"
                       min="1"
                       step="1">

                <button class="btn btn-warning mt-3 w-100"
                        onclick="addToCart(${product.id})">
                    Add to Cart 🛒
                </button>

            </div>
        `;

        productList.appendChild(card);

    });

}


// 6. UPDATE PRICE WHEN PACK CHANGES

function updatePrice(productId) {

    const product = products.find(p => p.id === productId);

    const pack = document.getElementById(`pack-${productId}`).value;

    const price = pack === "100"
        ? product.price100
        : product.price500;

    document.getElementById(`price-${productId}`).textContent =
        formatPrice(price);

}


// 7. ADD PRODUCT TO CART

function addToCart(productId) {

    const product = products.find(p => p.id === productId);

    const pack = document.getElementById(`pack-${productId}`).value;

    const quantity = Number(
        document.getElementById(`quantity-${productId}`).value
    );

    if (!Number.isInteger(quantity) || quantity < 1) {
        alert("Please enter a valid quantity.");
        return;
    }

    const price = pack === "100"
        ? product.price100
        : product.price500;

    const existingItem = cart.find(item =>
        item.id === productId && item.pack === pack
    );

    if (existingItem) {

        existingItem.quantity += quantity;

    } else {

        cart.push({
            id: productId,
            name: product.name,
            pack: pack,
            price: price,
            quantity: quantity
        });

    }

    updateCart();

    alert(product.name + " added to cart!");

}


// 8. UPDATE CART

function updateCart() {

    const cartItems = document.getElementById("cart-items");

    const cartCount = document.getElementById("cart-count");

    const cartTotal = document.getElementById("cart-total");

    cartItems.innerHTML = "";

    let total = 0;
    let totalQuantity = 0;

    cart.forEach((item, index) => {

        const itemTotal = item.price * item.quantity;

        total += itemTotal;
        totalQuantity += item.quantity;

        const row = document.createElement("div");

        row.className = "cart-item";

        row.innerHTML = `
            <div>
                <strong>${item.name}</strong>
                <p>${item.pack}g × ${item.quantity}</p>
            </div>

            <div>
                <strong>${formatPrice(itemTotal)}</strong>

                <button class="btn btn-sm btn-danger ms-2"
                        onclick="removeFromCart(${index})">
                    Remove
                </button>
            </div>
        `;

        cartItems.appendChild(row);

    });

    cartCount.textContent =
        totalQuantity + " pack(s) in your cart";

    cartTotal.textContent =
        "Total: " + formatPrice(total);

}


// 9. REMOVE PRODUCT FROM CART

function removeFromCart(index) {

    cart.splice(index, 1);

    updateCart();

}


// 10. CHECKOUT - SAVE ORDER TO FLASK DATABASE

async function checkout() {

    if (cart.length === 0) {
        alert("Your shopping cart is empty!");
        return;
    }

    const name = document.getElementById("customer-name").value.trim();

    const phone = document.getElementById("customer-phone").value.trim();

    const address = document.getElementById("customer-address").value.trim();

    const pincode = document.getElementById("customer-pincode").value.trim();

    const notes = document.getElementById("delivery-notes").value.trim();


    // VALIDATE CUSTOMER DETAILS

    if (!name || !phone || !address || !pincode) {
        alert("Please fill in all required customer details.");
        return;
    }

    if (!/^[6-9]\d{9}$/.test(phone)) {
        alert("Please enter a valid 10-digit Indian mobile number.");
        return;
    }

    if (!/^\d{6}$/.test(pincode)) {
        alert("Please enter a valid 6-digit pincode.");
        return;
    }


    // PREPARE ORDER DATA FOR FLASK

    const orderData = {

        customer_name: name,

        customer_phone: phone,

        customer_address: address,

        pincode: pincode,

        notes: notes,

        items: cart.map(item => ({

            product_name: item.name,

            pack_size: Number(item.pack),

            quantity: item.quantity

        }))

    };


    const checkoutButton = document.getElementById("checkout-button");

    checkoutButton.disabled = true;

    checkoutButton.textContent = "Saving your order...";


    // OPEN A WINDOW WHILE THE USER CLICK IS ACTIVE
    // This helps avoid the browser blocking WhatsApp later.

    const whatsappWindow = window.open("about:blank", "_blank");


    try {

        // SEND ORDER TO FLASK BACKEND

        const response = await fetch(API_URL, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(orderData)

        });


        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Unable to save your order.");
        }


        // ORDER SAVED SUCCESSFULLY

        const orderId = result.order_id;

        const total = Number(
            result.total ?? result.total_amount
        );


        // CREATE WHATSAPP MESSAGE

        let message = "🌶️ *MAMI'S MASALA - NEW ORDER*\n\n";

        message += "*ORDER ID: #" + orderId + "*\n\n";

        message += "*CUSTOMER DETAILS*\n";

        message += "Name: " + name + "\n";

        message += "Mobile: " + phone + "\n";

        message += "Address: " + address + "\n";

        message += "Pincode: " + pincode + "\n";

        if (notes) {
            message += "Instructions: " + notes + "\n";
        }

        message += "\n*ORDER DETAILS*\n";

        cart.forEach((item, index) => {

            const itemTotal = item.price * item.quantity;

            message += "\n" + (index + 1) + ". " + item.name + "\n";

            message += "Pack: " + item.pack + "g\n";

            message += "Quantity: " + item.quantity + "\n";

            message += "Subtotal: ₹" + itemTotal.toFixed(2) + "\n";

        });

        message += "\n--------------------\n";

        message += "*TOTAL: ₹" + total.toFixed(2) + "*\n";

        message += "\nPlease confirm my order. Thank you! ❤️";


        // OPEN WHATSAPP AFTER DATABASE SAVE

        const whatsappURL =
            "https://wa.me/" +
            WHATSAPP_NUMBER +
            "?text=" +
            encodeURIComponent(message);


        if (whatsappWindow && !whatsappWindow.closed) {

            whatsappWindow.location.href = whatsappURL;

        } else {

            window.location.href = whatsappURL;

        }


        alert("Order #" + orderId + " saved successfully!");


    } catch (error) {

        // CLOSE EMPTY WHATSAPP WINDOW IF ORDER FAILED

        if (whatsappWindow && !whatsappWindow.closed) {
            whatsappWindow.close();
        }

        console.error("Checkout error:", error);

        alert(
            "Your order could not be saved.\n\n" +
            error.message +
            "\n\nPlease try again."
        );

    } finally {

        checkoutButton.disabled = false;

        checkoutButton.textContent = "Confirm Order on WhatsApp";

    }

}


// 11. START WEBSITE

displayProducts();

updateCart();

