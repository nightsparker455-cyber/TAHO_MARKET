
from flask import (
    Flask, request, session,
    redirect, url_for, render_template_string,
    abort
)
import secrets
import os

app = Flask(__name__)

# Development secret. Set a private environment variable
# before using this application beyond local testing.
app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "development-only-change-this-secret"
)

PRODUCTS = [
    {
        "id": 1,
        "name": "iPhone 16",
        "price": 799,
        "category": "Phones",
        "emoji": "📱"
    },
    {
        "id": 2,
        "name": "Samsung Galaxy",
        "price": 699,
        "category": "Phones",
        "emoji": "📱"
    },
    {
        "id": 3,
        "name": "Gaming Laptop",
        "price": 1200,
        "category": "Computers",
        "emoji": "💻"
    },
    {
        "id": 4,
        "name": "Wireless Headphones",
        "price": 89,
        "category": "Accessories",
        "emoji": "🎧"
    },
    {
        "id": 5,
        "name": "Smart Watch",
        "price": 149,
        "category": "Accessories",
        "emoji": "⌚"
    },
    {
        "id": 6,
        "name": "Digital Camera",
        "price": 450,
        "category": "Electronics",
        "emoji": "📷"
    },
]

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>TAHO MARKET</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f4f5f8;
            color: #222;
        }

        header {
            background: #14213d;
            color: white;
            padding: 22px 7%;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 15px;
        }

        header h1 {
            margin: 0;
            color: #fca311;
        }

        header a {
            color: white;
            text-decoration: none;
            font-weight: bold;
        }

        .hero {
            background: #e5eaf3;
            padding: 55px 7%;
        }

        .hero h2 {
            font-size: 38px;
            margin-bottom: 10px;
        }

        .search {
            padding: 30px 7%;
            display: flex;
            gap: 10px;
        }

        input {
            padding: 13px;
            border: 1px solid #ccc;
            border-radius: 7px;
            width: 100%;
            font-size: 16px;
        }

        button {
            background: #fca311;
            border: none;
            padding: 13px 20px;
            border-radius: 7px;
            cursor: pointer;
            font-weight: bold;
        }

        .products {
            padding: 10px 7% 50px;
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 22px;
        }

        .card {
            background: white;
            padding: 25px;
            border-radius: 12px;
            text-align: center;
            box-shadow: 0 3px 12px #00000010;
        }

        .emoji {
            font-size: 65px;
            padding: 15px;
        }

        .price {
            color: #16834a;
            font-size: 22px;
            font-weight: bold;
        }

        .card form {
            margin-top: 15px;
        }

        .cart {
            padding: 30px 7%;
            background: white;
            min-height: 300px;
        }

        .cart-item {
            padding: 15px 0;
            border-bottom: 1px solid #ddd;
        }

        footer {
            background: #14213d;
            color: white;
            text-align: center;
            padding: 25px;
        }
    </style>
</head>

<body>

<header>
    <h1>TAHO MARKET</h1>
    <a href="/">Home</a>
    <a href="/cart">🛒 Shopping Cart ({{ cart_count }})</a>
</header>

{% if page == "home" %}

<section class="hero">
    <h2>Welcome to TAHO MARKET</h2>
    <p>Discover products. Find great deals. Shop online.</p>
</section>

<form class="search" method="GET" action="/">
    <input name="q" placeholder="Search products..."
           value="{{ query }}">
    <button type="submit">Search</button>
</form>

<section class="products">

{% for product in products %}
<div class="card">
    <div class="emoji">{{ product.emoji }}</div>

    <h3>{{ product.name }}</h3>

    <p>{{ product.category }}</p>

    <p class="price">${{ "%.2f"|format(product.price) }}</p>

    <form method="POST" action="/add/{{ product.id }}">
        <input type="hidden" name="csrf"
               value="{{ csrf }}">
        <button type="submit">Add to Cart</button>
    </form>
</div>
{% else %}
<p>No products found.</p>
{% endfor %}

</section>

{% else %}

<section class="cart">
    <h2>Your Shopping Cart 🛒</h2>

    {% for item in cart_items %}
    <div class="cart-item">
        <h3>{{ item.product.name }}</h3>

        <p>Quantity: {{ item.quantity }}</p>

        <p>${{ "%.2f"|format(item.total) }}</p>

        <form method="POST"
              action="/remove/{{ item.product.id }}">
            <input type="hidden" name="csrf"
                   value="{{ csrf }}">
            <button type="submit">Remove</button>
        </form>
    </div>
    {% else %}
    <p>Your cart is empty.</p>
    {% endfor %}

    <h2>Total: ${{ "%.2f"|format(total) }}</h2>

    <a href="/">Continue Shopping</a>
</section>

{% endif %}

<footer>
    <p>TAHO MARKET © 2026</p>
    <p>Shopping made simple.</p>
</footer>

</body>
</html>
"""


def get_cart():
    return session.get("cart", {})


def get_csrf():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(32)
    return session["csrf"]


@app.before_request
def protect_posts():
    if request.method == "POST":
        supplied = request.form.get("csrf", "")
        expected = session.get("csrf", "")

        if not expected or not secrets.compare_digest(
            supplied, expected
        ):
            abort(403, "Invalid security token")


@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/")
def home():
    query = request.args.get("q", "").strip().lower()

    products = [
        p for p in PRODUCTS
        if query in p["name"].lower()
        or query in p["category"].lower()
    ]

    cart_count = sum(
        get_cart().values()
    )

    return render_template_string(
        HTML,
        page="home",
        products=products,
        query=query,
        cart_count=cart_count,
        csrf=get_csrf()
    )


@app.route("/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = next(
        (p for p in PRODUCTS if p["id"] == product_id),
        None
    )

    if product is None:
        abort(404)

    cart = get_cart()
    key = str(product_id)

    # Limit each product to 20 units in the demo.
    cart[key] = min(cart.get(key, 0) + 1, 20)

    session["cart"] = cart

    return redirect(url_for("home"))


@app.route("/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart = get_cart()
    cart.pop(str(product_id), None)
    session["cart"] = cart

    return redirect(url_for("cart"))


@app.route("/cart")
def cart():
    cart_items = []
    total = 0

    for product_id, quantity in get_cart().items():
        product = next(
            (p for p in PRODUCTS if p["id"] == int(product_id)),
            None
        )

        if product:
            item_total = product["price"] * quantity
            total += item_total

            cart_items.append({
                "product": product,
                "quantity": quantity,
                "total": item_total
            })

    return render_template_string(
        HTML,
        page="cart",
        cart_items=cart_items,
        total=total,
        cart_count=sum(get_cart().values()),
        csrf=get_csrf()
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
