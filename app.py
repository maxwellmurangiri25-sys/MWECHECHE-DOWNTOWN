import json, os
from datetime import datetime, timedelta
from flask import Flask, request, redirect

app = Flask(__name__)
DATA_FILE = "data.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        return [], []
    with open(DATA_FILE) as f:
        d = json.load(f)
        return d.get("beers", []), d.get("sales", [])

def save_data(beers, sales):
    with open(DATA_FILE, "w") as f:
        json.dump({"beers": beers, "sales": sales}, f, indent=2)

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
    beers, sales = load_data()
    week_ago = datetime.now() - timedelta(days=7)
    week_sales = [s for s in sales if s["date"] >= week_ago.strftime("%Y-%m-%d")]
    week_revenue = sum(s["qty"] * s["selling"] for s in week_sales)
    week_profit = sum(s["qty"] * (s["selling"] - s["buying"]) for s in week_sales)
    week_qty = sum(s["qty"] for s in week_sales)
    rows = ""
    for b in beers:
        rows += f"<tr><td>{b['name']}</td><td>{b['buying']}</td><td>{b['selling']}</td><td>{b['stock']}</td><td>{b['date']}</td><td><a href='/sell/{b['name']}'>UZA</a> | <a class='edit' href='/edit/{b['name']}'>EDIT</a> | <a class='del' href='/delete/{b['name']}'>DELETE</a></td></tr>"
    srows = ""
    for i, s in enumerate(reversed(sales)):
        rev = s["qty"] * s["selling"]
        prof = s["qty"] * (s["selling"] - s["buying"])
        real_idx = len(sales) - 1 - i
        srows += f"<tr><td>{s['date']}</td><td>{s['name']}</td><td>{s['qty']}</td><td>{rev}</td><td>{prof}</td><td><a class='del' href='/delete_sale/{real_idx}'>DELETE</a></td></tr>"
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
    beers, sales = load_data()
    if request.method == "POST":
        name = request.form["name"]
        buying = int(request.form["buying"])
        selling = int(request.form["selling"])
        qty = int(request.form["qty"])
        date = request.form["date"]
        found = None
        for b in beers:
            if b["name"] == name:
                found = b
        if found:
            found["stock"] += qty
            found["buying"] = buying
            found["selling"] = selling
            found["date"] = date
        else:
            beers.append({"name": name, "buying": buying, "selling": selling, "stock": qty, "date": date})
        save_data(beers, sales)
        return redirect("/")
    return f"""
    {STYLE}
    <div class='box'><h1>ONGEZA BEER</h1>
    <form method='POST'>
    Jina: <input name='name' required><br>
    Buying: <input name='buying' type='number' required><br>
    Selling: <input name='selling' type='number' required><br>
    Qty Added: <input name='qty' type='number' required><br>
    Date: <input name='date' type='date' required><br>
    <button>SAVE</button>
    </form><br><a href='/'>⬅ Rudi</a></div>
    """

@app.route("/edit/<name>", methods=["GET", "POST"])
def edit(name):
    beers, sales = load_data()
    beer = None
    for b in beers:
        if b["name"] == name:
            beer = b
    if not beer:
        return redirect("/")
    if request.method == "POST":
        beer["name"] = request.form["name"]
        beer["buying"] = int(request.form["buying"])
        beer["selling"] = int(request.form["selling"])
        beer["stock"] = int(request.form["stock"])
        beer["date"] = request.form["date"]
        save_data(beers, sales)
        return redirect("/")
    return f"""
    {STYLE}
    <div class='box'><h1>EDIT {beer['name']}</h1>
    <form method='POST'>
    Jina: <input name='name' value='{beer['name']}' required><br>
    Buying: <input name='buying' type='number' value='{beer['buying']}' required><br>
    Selling: <input name='selling' type='number' value='{beer['selling']}' required><br>
    Stock: <input name='stock' type='number' value='{beer['stock']}' required><br>
    Date: <input name='date' type='date' value='{beer['date']}' required><br>
    <button>SAVE CHANGES</button>
    </form><br><a href='/'>⬅ Rudi</a></div>
    """

@app.route("/delete/<name>")
def delete(name):
    beers, sales = load_data()
    beers = [b for b in beers if b["name"] != name]
    save_data(beers, sales)
    return redirect("/")

@app.route("/delete_sale/<int:idx>")
def delete_sale(idx):
    beers, sales = load_data()
    if 0 <= idx < len(sales):
        sales.pop(idx)
        save_data(beers, sales)
    return redirect("/")

@app.route("/sell/<name>", methods=["GET", "POST"])
def sell(name):
    beers, sales = load_data()
    if request.method == "POST":
        qty = int(request.form["qty"])
        date = request.form["date"]
        for b in beers:
            if b["name"] == name:
                b["stock"] -= qty
                sales.append({"name": name, "qty": qty, "buying": b["buying"], "selling": b["selling"], "date": date})
        save_data(beers, sales)
        return redirect("/")
    return f"""
    {STYLE}
    <div class='box'><h1>UZA {name}</h1>
    <form method='POST'>
    Qty: <input name='qty' type='number' required><br>
    Date: <input name='date' type='date' required><br>
    <button>UZA</button>
    </form><br><a href='/'>⬅ Rudi</a></div>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
