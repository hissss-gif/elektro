from flask import Flask, render_template, request, redirect, url_for, session, flash
from collections import defaultdict

app = Flask(__name__)
app.secret_key = "change-this-secret-key-before-deploying"

PRODUCTS = [
    {"id": 1, "name": "Кабель ВВГнг 3×2.5", "category": "Кабелі", "price": 42, "unit": "м", "desc": "Мідний силовий кабель для електромонтажу.", "icon": "〰️", "tag": "Популярне"},
    {"id": 2, "name": "Розетка із заземленням", "category": "Розетки", "price": 135, "unit": "шт.", "desc": "Універсальна біла розетка для дому.", "icon": "🔌", "tag": ""},
    {"id": 3, "name": "Вимикач одноклавішний", "category": "Вимикачі", "price": 89, "unit": "шт.", "desc": "Лаконічний вимикач для внутрішнього монтажу.", "icon": "◐", "tag": ""},
    {"id": 4, "name": "Автоматичний вимикач 16А", "category": "Автоматика", "price": 165, "unit": "шт.", "desc": "Модульний автоматичний вимикач.", "icon": "▤", "tag": "Хіт"},
    {"id": 5, "name": "LED лампа 12 Вт", "category": "Освітлення", "price": 75, "unit": "шт.", "desc": "Енергоощадна лампа з нейтральним світлом.", "icon": "💡", "tag": ""},
    {"id": 6, "name": "Розподільча коробка", "category": "Монтаж", "price": 32, "unit": "шт.", "desc": "Коробка для з'єднання та розгалуження проводів.", "icon": "▣", "tag": ""},
    {"id": 7, "name": "Подовжувач 3 розетки", "category": "Аксесуари", "price": 249, "unit": "шт.", "desc": "Побутовий подовжувач для повсякденного використання.", "icon": "🔋", "tag": ""},
    {"id": 8, "name": "Ізоляційна стрічка", "category": "Монтаж", "price": 28, "unit": "шт.", "desc": "Ізоляційна стрічка для електромонтажних робіт.", "icon": "▰", "tag": ""},
]
CATEGORIES = ["Усі", "Кабелі", "Розетки", "Вимикачі", "Автоматика", "Освітлення", "Монтаж", "Аксесуари"]

def cart_details():
    cart = session.get("cart", {})
    rows, total = [], 0
    for product in PRODUCTS:
        qty = int(cart.get(str(product["id"]), 0))
        if qty:
            subtotal = qty * product["price"]
            rows.append({"product": product, "qty": qty, "subtotal": subtotal})
            total += subtotal
    return rows, total

@app.route("/")
def index():
    category = request.args.get("category", "Усі")
    search = request.args.get("q", "").strip().lower()
    products = PRODUCTS
    if category != "Усі":
        products = [p for p in products if p["category"] == category]
    if search:
        products = [p for p in products if search in p["name"].lower() or search in p["desc"].lower()]
    _, cart_total = cart_details()
    cart_count = sum(int(v) for v in session.get("cart", {}).values())
    return render_template("index.html", products=products, categories=CATEGORIES,
                           active_category=category, search=search,
                           cart_count=cart_count, cart_total=cart_total)

@app.post("/cart/add/<int:product_id>")
def add_to_cart(product_id):
    if not any(p["id"] == product_id for p in PRODUCTS):
        return redirect(url_for("index"))
    cart = session.get("cart", {})
    key = str(product_id)
    cart[key] = int(cart.get(key, 0)) + 1
    session["cart"] = cart
    flash("Товар додано до кошика.")
    return redirect(request.referrer or url_for("index"))

@app.route("/cart")
def cart():
    rows, total = cart_details()
    return render_template("cart.html", rows=rows, total=total,
                           cart_count=sum(r["qty"] for r in rows))

@app.post("/cart/update")
def update_cart():
    cart = session.get("cart", {})
    for key in list(cart):
        try:
            qty = max(0, min(99, int(request.form.get(key, 0))))
        except ValueError:
            qty = 0
        if qty == 0:
            cart.pop(key, None)
        else:
            cart[key] = qty
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.post("/checkout")
def checkout():
    rows, total = cart_details()
    if not rows:
        flash("Кошик порожній.")
        return redirect(url_for("cart"))
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    if not name or not phone:
        flash("Вкажіть ім'я та номер телефону.")
        return redirect(url_for("cart"))
    # Демо-режим: замовлення не надсилається власнику автоматично.
    session["cart"] = {}
    return render_template("success.html", name=name, phone=phone, rows=rows, total=total)

if __name__ == "__main__":
    app.run(debug=True)
