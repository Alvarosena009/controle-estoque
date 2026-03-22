from flask import Flask, render_template, request, redirect, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "123"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///banco.db'
db = SQLAlchemy(app)

# ---------------- MODELOS ----------------
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))
    login = db.Column(db.String(50), unique=True)
    senha = db.Column(db.String(200))
    perfil = db.Column(db.String(20))

class Produto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))
    quantidade = db.Column(db.Integer)
    quantidade_minima = db.Column(db.Integer)

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = Usuario.query.filter_by(login=request.form["login"]).first()

        if user and check_password_hash(user.senha, request.form["senha"]):
            session["perfil"] = user.perfil
            return redirect("/dashboard")

        flash("Login inválido")

    return render_template("login.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "perfil" not in session:
        return redirect("/")

    produtos = Produto.query.all()
    return render_template("dashboard.html", produtos=produtos)

# ---------------- CADASTRO PRODUTO ----------------
@app.route("/produto", methods=["GET","POST"])
def produto():
    if "perfil" not in session:
        return redirect("/")

    if request.method == "POST":
        novo = Produto(
            nome=request.form["nome"],
            quantidade=int(request.form["quantidade"]),
            quantidade_minima=int(request.form["minimo"])
        )
        db.session.add(novo)
        db.session.commit()

        return redirect("/dashboard")

    return render_template("cadastro_produto.html")

# ---------------- MOVIMENTAÇÃO ----------------
@app.route("/movimentar/<int:id>", methods=["POST"])
def movimentar(id):
    produto = Produto.query.get(id)

    tipo = request.form["tipo"]
    quantidade = int(request.form["quantidade"])

    if tipo == "entrada":
        produto.quantidade += quantidade
    else:
        produto.quantidade -= quantidade

    db.session.commit()
    return redirect("/dashboard")

# ---------------- CADASTRO USUÁRIO ----------------
@app.route("/usuario", methods=["GET","POST"])
def usuario():
    if session.get("perfil") != "Administrador":
        return "Acesso negado"

    if request.method == "POST":
        novo = Usuario(
            nome=request.form["nome"],
            login=request.form["login"],
            senha=generate_password_hash(request.form["senha"]),
            perfil=request.form["perfil"]
        )
        db.session.add(novo)
        db.session.commit()

        return redirect("/dashboard")

    return render_template("cadastro_usuario.html")

# ---------------- START ----------------
if __name__ == "__main__":
    db.create_all()
    app.run(debug=True)