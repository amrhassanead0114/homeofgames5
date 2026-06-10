from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory
import json, os

app = Flask(__name__)

# مسار لقراءة ملفات الـ JSON (الألعاب والإكسسوارات)
@app.route('/<filename>.json')
def serve_json(filename):
    return send_from_directory(os.getcwd(), f"{filename}.json")

PASSWORD = "010044"

def get_data(file):
    if not os.path.exists(file): return []
    try:
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)
    except: return []

def save_data(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.route('/')
def home(): return render_template('index.html')

@app.route('/data.html')
def data_page(): return render_template('data.html')

@app.route('/accessories.html')
def acc_page(): return render_template('accessories.html')

@app.route('/admin', methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == PASSWORD:
            return render_template("admin_choice.html")
        return render_template("admin_login.html", error="خطأ في الباسورد")
    return render_template("admin_login.html")

@app.route('/admin/games')
def admin_games():
    return render_template("admin_games.html", games=get_data("games.json"))

@app.route('/admin/acc')
def admin_acc():
    return render_template("admin_acc.html", items=get_data("accessories.json"))

@app.route('/add/<type>', methods=["POST"])
def add(type):
    file = "games.json" if type == "game" else "accessories.json"
    data = get_data(file)
    try:
        new_item = {"name": request.form["name"], "image": request.form["image"]}
        if type == "game": new_item["size"] = float(request.form["val"])
        else: new_item["price"] = request.form["val"]
        data.append(new_item)
        save_data(file, data)
    except Exception as e: print(f"Error adding: {e}")
    return redirect(url_for('admin_games' if type == "game" else 'admin_acc'))

@app.route('/edit/<type>/<int:index>', methods=["POST"])
def edit(type, index):
    file = "games.json" if type == "game" else "accessories.json"
    data = get_data(file)
    if 0 <= index < len(data):
        try:
            data[index]["name"] = request.form["name"]
            data[index]["image"] = request.form["image"]
            if type == "game": data[index]["size"] = float(request.form["val"])
            else: data[index]["price"] = request.form["val"]
            save_data(file, data)
        except Exception as e: print(f"Error editing: {e}")
    return redirect(url_for('admin_games' if type == "game" else 'admin_acc'))

@app.route('/delete/<type>/<int:index>', methods=["POST"])
def delete(type, index):
    file = "games.json" if type == "game" else "accessories.json"
    data = get_data(file)
    if 0 <= index < len(data):
        del data[index]
        save_data(file, data)
    return redirect(url_for('admin_games' if type == "game" else 'admin_acc'))

if __name__ == "__main__":
    app.run(debug=True, port=5000)