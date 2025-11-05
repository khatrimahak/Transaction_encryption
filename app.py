from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from encrypt_util import encrypt_message, decrypt_message
from models import db, User, Product, Transaction
import random, qrcode, os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'qsNCsoXdey9Co3SdqqiUt93C2PSk6uUo-hm9tuLAvRs='
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:purva12@localhost/transactions_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

OTP_DB = {}  # Temporary in-memory OTP store

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    products = Product.query.all()
    return render_template('index.html', products=products)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash("Username already exists")
            return render_template('register.html')
        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()
        flash("Registered successfully")
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('dashboard'))
        flash("Login failed")
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    transactions = Transaction.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', transactions=transactions, decrypt=decrypt_message)

@app.route('/buy/<int:prod_id>', methods=['GET', 'POST'])
@login_required
def buy(prod_id):
    product = Product.query.get(prod_id)
    if request.method == 'POST':
        enc_card = encrypt_message(request.form['card_number'])
        enc_name = encrypt_message(request.form['name'])
        enc_cvv = encrypt_message(request.form['cvv'])
        enc_expiry = encrypt_message(request.form['expiry'])
        trans = Transaction(
            user_id=current_user.id, amount=product.price,
            encrypted_card=enc_card, encrypted_name=enc_name,
            encrypted_cvv=enc_cvv, encrypted_expiry=enc_expiry)
        db.session.add(trans)
        db.session.commit()

        trans_id = trans.id
        otp = str(random.randint(100000, 999999))
        OTP_DB[trans_id] = otp
        print(f"[DEBUG] OTP for transaction {trans_id} is {otp}")  # Simulate sending OTP
        return redirect(url_for('otp', trans_id=trans_id))
    return render_template('purchase.html', product=product)

@app.route('/otp/<int:trans_id>', methods=['GET', 'POST'])
@login_required
def otp(trans_id):
    if request.method == 'POST':
        otp_entered = request.form['otp']
        if OTP_DB.get(trans_id) == otp_entered:
            trans = Transaction.query.get(trans_id)
            trans.verified = True
            db.session.commit()
            return redirect(url_for('dashboard'))
        flash('OTP incorrect')
    return render_template('otp.html')

@app.route('/qrpay/<int:prod_id>', methods=['GET', 'POST'])
@login_required
def qrpay(prod_id):
    product = Product.query.get(prod_id)
    os.makedirs('static/qrcodes', exist_ok=True)
    qr_path = f"static/qrcodes/{prod_id}.png"
    if not os.path.exists(qr_path):
        qr = qrcode.make(f"Pay {product.price} for product {product.name}")
        qr.save(qr_path)
    if request.method == 'POST':
        return redirect(url_for('buy', prod_id=prod_id))
    return render_template('qr_payment.html', product=product, qr_img=qr_path)

# ------------ INITIALIZE DATABASE HERE ------------
@app.before_request
def ensure_tables():
    if not hasattr(app, 'has_created_tables'):
        db.create_all()
        if not Product.query.first():
            db.session.add(Product(name="Book", price=500))
            db.session.add(Product(name="Headphones", price=900))
            db.session.commit()
        app.has_created_tables = True

# ------------ RUN APP ------------
if __name__ == "__main__":
    app.run(debug=True)
