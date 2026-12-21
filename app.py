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
        rows += f"<tr><td>{b['name']}</td><td>{b['buying']}</td><td>{b['selling']}</td><td>{b['stock']}</td><td>{b['date']}</td><td><a href='/sell/{b['name']}'>Uza</a></td></tr>"
    return f"""
    <h1>MWECHECHE DOWNTOWN</h1>
    <h2>Weekly Report</h2>
    <p>Chupa: <b>{week_qty}</b> | Mauzo: <b>{week_revenue}</b> | Faida: <b>{week_profit}</b></p>
    <a href='/add'>+ Ongeza Beer</a>
    <h2>Beers Stock</h2>
    <table border='1'><tr><th>Beer</th><th>Buying</th><th>Selling</th><th>Stock</th><th>Date Added</th><th>Action</th></tr>{rows}</table>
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
    return """
    <h1>Ongeza Beer</h1>
    <form method='POST'>
    Jina: <input name='name' required><br><br>
    Buying: <input name='buying' type='number' required><br><br>
    Selling: <input name='selling' type='number' required><br><br>
    Qty Added: <input name='qty' type='number' required><br><br>
    Date: <input name='date' type='date' required><br><br>
    <button>Save</button>
    </form>
    <a href='/'>Rudi</a>
    """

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
    <h1>Uza {name}</h1>
    <form method='POST'>
    Qty: <input name='qty' type='number' required><br><br>
    Date: <input name='date' type='date' required><br><br>
    <button>Uza</button>
    </form>
    <a href='/'>Rudi</a>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
