from __future__ import annotations

import os
from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "shop-outfit-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL", "sqlite:///shop_outfit.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(80), nullable=False, index=True)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(500), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class ContactMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


DEFAULT_PRODUCTS = [
    {
        "name": "Urban Essential Hoodie",
        "category": "Hoodies",
        "price": 49.99,
        "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=800&q=80",
        "description": "Soft fleece hoodie with a modern oversized fit.",
    },
    {
        "name": "Classic Denim Jacket",
        "category": "Jackets",
        "price": 74.99,
        "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?auto=format&fit=crop&w=800&q=80",
        "description": "All-season denim jacket made for effortless layering.",
    },
    {
        "name": "Minimal Crew T-Shirt",
        "category": "T-Shirts",
        "price": 24.99,
        "image": "https://images.unsplash.com/photo-1512436991641-6745cdb1723f?auto=format&fit=crop&w=800&q=80",
        "description": "Breathable premium cotton tee in neutral colors.",
    },
    {
        "name": "Tailored Smart Trousers",
        "category": "Bottoms",
        "price": 59.99,
        "image": "https://images.unsplash.com/photo-1473966968600-fa801b869a1a?auto=format&fit=crop&w=800&q=80",
        "description": "Sharp silhouette with stretch comfort for daily wear.",
    },
    {
        "name": "Street Runner Sneakers",
        "category": "Shoes",
        "price": 89.99,
        "image": "https://images.unsplash.com/photo-1460353581641-37baddab0fa2?auto=format&fit=crop&w=800&q=80",
        "description": "Lightweight sneakers engineered for style and movement.",
    },
    {
        "name": "Signature Crossbody Bag",
        "category": "Accessories",
        "price": 44.99,
        "image": "https://images.unsplash.com/photo-1594223274512-ad4803739b7c?auto=format&fit=crop&w=800&q=80",
        "description": "Compact vegan-leather bag for essentials on the go.",
    },
]


def bootstrap_database() -> None:
    db.create_all()

    if Product.query.count() == 0:
        db.session.bulk_insert_mappings(Product, DEFAULT_PRODUCTS)
        db.session.commit()


def get_cart_ids() -> list[int]:
    return session.get("cart", [])


def cart_count() -> int:
    return len(get_cart_ids())


@app.context_processor
def inject_cart_count() -> dict[str, int]:
    return {"cart_count": cart_count()}


@app.route("/")
def home():
    featured = Product.query.order_by(Product.created_at.desc()).limit(3).all()
    categories = sorted({product.category for product in Product.query.all()})
    return render_template("index.html", featured=featured, categories=categories)


@app.route("/shop")
def shop():
    selected_category = request.args.get("category", "All")

    product_query = Product.query.order_by(Product.created_at.desc())
    if selected_category != "All":
        product_query = product_query.filter_by(category=selected_category)

    products = product_query.all()
    categories = ["All"] + [
        category[0] for category in db.session.query(Product.category).distinct().all()
    ]
    categories.sort(key=lambda x: (x != "All", x))

    return render_template(
        "shop.html",
        products=products,
        categories=categories,
        selected_category=selected_category,
    )


@app.route("/product/<int:product_id>")
def product_detail(product_id: int):
    product = Product.query.get(product_id)
    if product is None:
        flash("Product not found.")
        return render_template("404.html"), 404
    return render_template("product.html", product=product)


@app.route("/cart")
def cart():
    ids = get_cart_ids()
    products = Product.query.filter(Product.id.in_(ids)).all() if ids else []
    total = sum(product.price for product in products)
    return render_template("cart.html", products=products, total=total)


@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id: int):
    product = Product.query.get(product_id)
    if product is None:
        flash("Product not found.")
        return redirect(url_for("shop"))

    cart_ids = get_cart_ids()
    if product_id not in cart_ids:
        cart_ids.append(product_id)
        session["cart"] = cart_ids
        flash(f"{product.name} added to cart.")
    else:
        flash(f"{product.name} is already in your cart.")

    return redirect(request.referrer or url_for("shop"))


@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id: int):
    cart_ids = get_cart_ids()
    if product_id in cart_ids:
        cart_ids.remove(product_id)
        session["cart"] = cart_ids
        flash("Item removed from cart.")

    return redirect(url_for("cart"))


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Please complete all contact fields.")
            return redirect(url_for("contact"))

        db.session.add(ContactMessage(name=name, email=email, message=message))
        db.session.commit()
        flash(f"Thanks {name}! We received your message and will reply soon.")
        return redirect(url_for("contact"))

    return render_template("contact.html")


@app.route("/admin/messages")
def admin_messages():
    messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template("messages.html", messages=messages)


with app.app_context():
    bootstrap_database()


if __name__ == "__main__":
    app.run(debug=True)
