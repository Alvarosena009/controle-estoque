from py.app import db

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))
    login = db.Column(db.String(50), unique=True)
    senha = db.Column(db.String(200))
    perfil = db.Column(db.String(20))