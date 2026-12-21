import os
from datetime import datetime, timedelta
from flask import Flask, request, redirect
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
DATABASE_URL = os.environ.get("DATABASE_URL")

def get_db():
    conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS beers (name TEXT PRIMARY KEY, buying INT, selling INT, stock INT, date TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS sales (id SERIAL PRIMARY KEY, name TEXT, qty INT, buying INT, selling INT, date TEXT)")
    conn.commit()
    cur.close(); conn.close()

init_db()

STYLE = """
<style>
body{font-family:Arial;background:#111;color:#fff;margin:0;padding:15px}
h1{text-align:center;color:#FFD700;font-size:32px}
.card{background:#222;padding:15px;border-radius:12px;text-align:center;margin:10px 0}
.card b{color:#00FF88;font-size:20px}
.btn{display:block;background:#FFD700;color:#000;text-align:center;padding:14px;border-radius:10px;font-weight:bold;text-decoration:none;margin:15px 0}
table{width:100%;border-collapse:collapse;background:#222;border-radius:10px;display:block;overflow-x:auto;white-space:nowrap;font-size:13px}
th{background:#FFD700;color:#000;padding:8px}
td{padding:8px;text-align:center;border-bottom:1px solid #444}
a{color:#00FF88;text-decoration:none;font-weight:bold}
input{width:100%;padding:12px;margin:5px 0;border-radius:8px;border:none}
button{background:#FFD700;padding:14px;width:100%;border:none;border-radius:10px;font-weight:bold;font-size:16px}
.box{background:#222;padding:15px;border-radius:12px}
.edit{color:#FFD700}
.del{color:#FF4444}
</style>
"""

@app.route("/")
def home():
    conn = get_db(); cur = conn.cursor()
    cur.execute("SELECT * FROM beers ORDER BY name"); beers = cur.fetchall()
    cur.execute("SELECT * FROM sales ORDER BY id DESC"); sales = cur.fetchall()
    cur.close(); conn.close()
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    week_sales = [s for s in sales if s["date"] >= week_ago]
    week_revenue = sum(s["qty"] * s["selling"] for s in week_sales)
    week_profit = sum(s["qty"] * (s["selling"] - s["buying"]) for s in week_sales)
    week_qty = sum(s["qty"] for s in week_sales)
    rows = ""
    for b in beers:
        rows += f"<tr><td>{b['name']}</td><td>{b['buying']}</td><td>{b['selling']}</td><td>{b['stock']}</td><td>{b['date']}</td><td><a href='/sell/{b['name']}'>UZA</a> | <a class='edit' href='/edit/{b['name']}'>EDIT</a> | <a class='del' href='/delete/{b['name']}'>DELETE</a></td></tr>"
    srows = ""
    for s in sales:
        rev = s["qty"] * s["selling"]
        prof = s["qty"] * (s["selling"] - s["buying"])
        srows += f"<tr><td>{s['date']}</td><td>{s['name']}</td><td>{s['qty']}</td><td>{rev}</td><td>{prof}</td><td><a class='del' href='/delete_sale/{s['id']}'>DELETE</a></td></tr>"
    return f"""
    {STYLE}
    <h1>🍻 MWECHECHE DOWNTOWN 🍻</h1>
    <div class='card'><h2>📊 WEEKLY REPORT</h2><p>Chupa: <b>{week_qty}</b> | Mauzo: <b>{week_revenue}</b> | Faida: <b>{week_profit}</b></p></div>
    <a class='btn' href='/add'>+ ONGEZA BEER</a>
    <h2>🍺 BEERS STOCK</h2>
    <table><tr><th>Beer</th><th>Buying</th><th>Selling</th><th>Stock</th><th>Date</th><th>Action</th></tr>{rows}</table>
    <h2>🧾 SALES - KWA SIKU</h2>
    <table><tr><th>Date</th><th>Beer</th><th>Qty</th><th>Mauzo</th><th>Faida</th><th>Action</th></tr>{srows}</table>
    """

@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        name = request.form["name"]; buying = int(request.form["buying"]); selling = int(request.form["selling"]); qty = int(request.form["qty"]); date = request.form["date"]
        conn = get_db(); cur = conn.cursor()
        cur.execute("SELECT * FROM beers WHERE name=%s", (name,)); found = cur.fetchone()
        if found:
            cur.execute("UPDATE beers SET stock=stock+%s, buying=%s, selling=%s, date=%s WHERE name=%s", (qty, buying, selling, date, name))
        else:
            cur.execute("INSERT INTO beers (name,buying,selling,stock,date) VALUES (%s,%s,%s,%s,%s)", (name, buying, selling, qty, date))
        conn.commit(); cur.close(); conn.close()
        return redirect("/")
    return f"""{STYLE}<div class='box'><h1>ONGEZA BEER</h1><form method='POST'>Jina: <input name='name' required><br>Buying: <input name='buying' type='number' required><br>Selling: <input name='selling' type='number' required><br>Qty Added: <input name='qty' type='number' required><br>Date: <input name='date' type='date' required><br><button>SAVE</button></form><br><a href='/'>⬅ Rudi</a></div>"""

@app.route("/edit/<name>", methods=["GET", "POST"])
def edit(name):
    conn = get_db(); cur = conn.cursor()
    cur.execute("SELECT * FROM beers WHERE name=%s", (name,)); beer = cur.fetchone()
    if not beer:
        cur.close(); conn.close(); return redirect("/")
    if request.method == "POST":
        nname = request.form["name"]; buying = int(request.form["buying"]); selling = int(request.form["selling"]); stock = int(request.form["stock"]); date = request.form["date"]
        cur.execute("UPDATE beers SET name=%s, buying=%s, selling=%s, stock=%s, date=%s WHERE name=%s", (nname, buying, selling, stock, date, name))
        conn.commit(); cur.close(); conn.close(); return redirect("/")
    cur.close(); conn.close()
    return f"""{STYLE}<div class='box'><h1>EDIT {beer['name']}</h1><form method='POST'>Jina: <input name='name' value='{beer['name']}' required><br>Buying: <input name='buying' type='number' value='{beer['buying']}' required><br>Selling: <input name='selling' type='number' value='{beer['selling']}' required><br>Stock: <input name='stock' type='number' value='{beer['stock']}' required><br>Date: <input name='date' type='date' value='{beer['date']}' required><br><button>SAVE CHANGES</button></form><br><a href='/'>⬅ Rudi</a></div>"""

@app.route("/delete/<name>")
def delete(name):
    conn = get_db(); cur = conn.cursor()
    cur.execute("DELETE FROM beers WHERE name=%s", (name,)); conn.commit(); cur.close(); conn.close()
    return redirect("/")

@app.route("/delete_sale/<int:id>")
def delete_sale(id):
    conn = get_db(); cur = conn.cursor()
    cur.execute("DELETE FROM sales WHERE id=%s", (id,)); conn.commit(); cur.close(); conn.close()
    return redirect("/")

@app.route("/sell/<name>", methods=["GET", "POST"])
def sell(name):
    if request.method == "POST":
        qty = int(request.form["qty"]); date = request.form["date"]
        conn = get_db(); cur = conn.cursor()
        cur.execute("SELECT * FROM beers WHERE name=%s", (name,)); b = cur.fetchone()
        if b:
            cur.execute("UPDATE beers SET stock=stock-%s WHERE name=%s", (qty, name))
            cur.execute("INSERT INTO sales (name,qty,buying,selling,date) VALUES (%s,%s,%s,%s,%s)", (name, qty, b["buying"], b["selling"], date))
        conn.commit(); cur.close(); conn.close()
        return redirect("/")
    return f"""{STYLE}<div class='box'><h1>UZA {name}</h1><form method='POST'>Qty: <input name='qty' type='number' required><br>Date: <input name='date' type='date' required><br><button>UZA</button></form><br><a href='/'>⬅ Rudi</a></div>"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
