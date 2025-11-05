from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Float, nullable=False)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    encrypted_card = db.Column(db.LargeBinary, nullable=False)
    encrypted_name = db.Column(db.LargeBinary)
    encrypted_cvv = db.Column(db.LargeBinary)
    encrypted_expiry = db.Column(db.LargeBinary)
    amount = db.Column(db.Float, nullable=False)
    verified = db.Column(db.Boolean, default=False)
