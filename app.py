import os
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret")  # replace in production

# ----- Mock product catalog (could be replaced with DB later) -----
PRODUCTS = [
    {
        "id": 1,
        "slug": "octo-tee",
        "name": "Octo Tee",
        "price": 499,
        "image": "/static/img/tshirt.png",
        "description": "Soft cotton t-shirt with a friendly octopus."
    },
    {
        "id": 2,
        "slug": "git-mug",
        "name": "Git Mug",
        "price": 299,
        "image": "/static/img/mug.png",
        "description": "Ceramic mug for long commit sessions."
    },
    {
        "id": 3,
        "slug": "sticker-pack",
        "name": "Sticker Pack",
        "price": 99,
        "image": "/static/img/stickers.png",
        "description": "A pack of 10 glossy Git stickers."
    }
]

def _get_product(pid: int):
    for p in PRODUCTS:
        if p["id"] == pid:
            return p
    return None

def _cart():
    session.setdefault("cart", {})
    return session["cart"]

def _cart_items_and_total():
    cart = _cart()
    items = []
    total = 0
    for pid_str, qty in cart.items():
        pid = int(pid_str)
        product = _get_product(pid)
        if not product:
            continue
        line_total = product["price"] * qty
        total += line_total
        items.append({"product": product, "qty": qty, "line_total": line_total})
    return items, total

# --------------------------- Routes ---------------------------
@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200

@app.route("/")
def index():
    items, total = _cart_items_and_total()
    return render_template("index.html", products=PRODUCTS, cart_items=items, cart_total=total)

@app.route("/product/<slug>")
def product_detail(slug):
    product = next((p for p in PRODUCTS if p["slug"] == slug), None)
    if not product:
        return render_template("404.html"), 404
    items, total = _cart_items_and_total()
    return render_template("product.html", product=product, cart_items=items, cart_total=total)

@app.route("/cart")
def cart_view():
    items, total = _cart_items_and_total()
    return render_template("cart.html", items=items, total=total)

@app.route("/cart/add/<int:pid>", methods=["POST"])
def cart_add(pid):
    cart = _cart()
    cart[str(pid)] = cart.get(str(pid), 0) + int(request.form.get("qty", 1))
    session.modified = True
    flash("Added to cart!", "success")
    return redirect(request.referrer or url_for("index"))

@app.route("/cart/remove/<int:pid>", methods=["POST"])
def cart_remove(pid):
    cart = _cart()
    cart.pop(str(pid), None)
    session.modified = True
    flash("Removed from cart.", "info")
    return redirect(url_for("cart_view"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items, total = _cart_items_and_total()
    if request.method == "POST":
        # In real app you'd process payment & persist the order.
        name = request.form.get("name", "Customer")
        address = request.form.get("address", "")
        if not items:
            flash("Your cart is empty.", "warning")
            return redirect(url_for("index"))
        # Clear the cart
        session["cart"] = {}
        session.modified = True
        return render_template("success.html", name=name, total=total)
    return render_template("checkout.html", items=items, total=total)

# Simple JSON APIs (handy for JS/AJAX or mobile apps)
@app.route("/api/products")
def api_products():
    return jsonify(PRODUCTS)

@app.route("/api/cart")
def api_cart():
    items, total = _cart_items_and_total()
    return jsonify({
        "items": [
            {"id": i["product"]["id"], "name": i["product"]["name"], "qty": i["qty"], "line_total": i["line_total"]}
            for i in items
        ],
        "total": total
    })

if __name__ == "__main__":
    # Bind to public address and port 5000 as requested.
    # Tip: set PUBLIC_HOST to your server's public IP or domain if you want to pin it.
    PUBLIC_HOST = os.getenv("PUBLIC_HOST", "0.0.0.0")
    app.run(host=PUBLIC_HOST, port=5000, debug=False)
