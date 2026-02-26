from flask import Flask, render_template, request, jsonify, redirect
import sqlite3

app = Flask(__name__)

# ------------------------
# CREAR BASE DE DATOS
# ------------------------
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS licenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            license_key TEXT,
            sold INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ------------------------
# REDIRECCIÓN PRINCIPAL
# yensxmod.com  →  yensxmod.com/generador
# ------------------------
@app.route("/")
def home():
    return redirect("/generador")

# ------------------------
# GENERADOR PÚBLICO
# yensxmod.com/generador
# ------------------------
@app.route("/generador")
def generador():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    product_list = []

    for product in products:
        cursor.execute(
            "SELECT COUNT(*) FROM licenses WHERE product_id=? AND sold=0",
            (product[0],)
        )
        stock = cursor.fetchone()[0]

        product_list.append({
            "id": product[0],
            "name": product[1],
            "stock": stock
        })

    conn.close()
    return render_template("index.html", products=product_list)

# ------------------------
# GENERAR LICENCIA (AJAX)
# ------------------------
@app.route("/buy/<int:product_id>")
def buy(product_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM licenses WHERE product_id=? AND sold=0 LIMIT 1",
        (product_id,)
    )
    license = cursor.fetchone()

    if license:
        cursor.execute(
            "UPDATE licenses SET sold=1 WHERE id=?",
            (license[0],)
        )
        conn.commit()
        conn.close()

        return jsonify({
            "status": "success",
            "license": license[2]
        })
    else:
        conn.close()
        return jsonify({
            "status": "error"
        })

# ------------------------
# PANEL ADMIN
# yensxmod.com/admin
# ------------------------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":

        # Crear producto
        if "product_name" in request.form:
            name = request.form["product_name"]
            cursor.execute(
                "INSERT INTO products (name) VALUES (?)",
                (name,)
            )
            conn.commit()

        # Agregar licencia
        if "license_key" in request.form:
            product_id = request.form["product_id"]
            key = request.form["license_key"]

            cursor.execute(
                "INSERT INTO licenses (product_id, license_key) VALUES (?, ?)",
                (product_id, key)
            )
            conn.commit()

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    conn.close()
    return render_template("admin.html", products=products)

# ------------------------
# INICIAR SERVIDOR
# ------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)