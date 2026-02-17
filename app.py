import os
from flask import Flask, render_template, request, redirect, session

app = Flask(__name__)
app.secret_key = "geheimnis-schlüssel"
DB_FILE = "datenbank.txt"

def load_user():
    if os.path.exists(DB_FILE) and os.path.getsize(DB_FILE) > 0:
        with open(DB_FILE, "r", encoding="utf-8") as d:
            return {line.split(": ")[0]: line.split(": ")[1].strip() for line in d if ": " in line}
    return None

@app.route('/')
def home():
    user = load_user()
    if not user: return redirect('/register')
    return render_template('index.html', step='login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name, alter, email = request.form['name'], int(request.form['alter']), request.form['email']
        pw, anrede = request.form['pw'], request.form['anrede']
        if alter < 18: return render_template('index.html', step='register', error="Mindestens 18 Jahre!")
        with open(DB_FILE, "w", encoding="utf-8") as f:
            f.write(f"Nachname: {name}\nAlter: {alter}\nE-Mail: {email}\nPasswort: {pw}\nAnrede: {anrede}\n")
        return redirect('/')
    return render_template('index.html', step='register')

@app.route('/login', methods=['POST'])
def login():
    user = load_user()
    if user and request.form['email'] == user['E-Mail'] and request.form['pw'] == user['Passwort']:
        session.update({'name': user['Nachname'], 'anrede': user['Anrede'], 'email': user['E-Mail'], 'alter': user['Alter']})
        return redirect('/menu')
    return render_template('index.html', step='login', error="Login fehlgeschlagen!")

@app.route('/menu')
def menu():
    if 'name' not in session: return redirect('/')
    return render_template('index.html', step='menu')

@app.route('/profit', methods=['POST'])
def profit():
    s, e, c, p = float(request.form['s']), float(request.form['e']), float(request.form['c']), float(request.form['p'])
    val = (p * s) - (e + (s * c))
    res = f"Profit: {val} €" if val > 0 else f"Loss: {abs(val)} €" if val < 0 else "Broke even"
    return render_template('index.html', step='menu', profit_res=res)

@app.route('/convert', methods=['POST'])
def convert():
    val = float(request.form['val'])
    t = request.form['type']
    if t == "0": res = f"{val} miles = {val * 1.60934:.2f} km"
    elif t == "1": res = f"{val} km = {val / 1.60934:.2f} miles"
    elif t == "2": res = f"{val} F = {(val - 32) * 5/9:.2f} C"
    else: res = f"{val} C = {(val * 9/5) + 32:.2f} F"
    return render_template('index.html', step='menu', conv_res=res)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)