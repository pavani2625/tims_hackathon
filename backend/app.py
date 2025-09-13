from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
import datetime

app = Flask(__name__)
CORS(app)

# --- Database Config ---
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:Tigerv_26@localhost:3306/timsdb"
app.config['JWT_SECRET_KEY'] = "hackathon-secret"

db = SQLAlchemy(app)
jwt = JWTManager(app)

# --- MODELS ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    stock = db.Column(db.Integer, default=0)
    reorder_point = db.Column(db.Integer, default=5)

class Supplier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    contact = db.Column(db.String(100))

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    change = db.Column(db.Integer)  # + for stock in, - for stock out
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)

# --- ROUTES ---
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    user = User.query.filter_by(username=data["username"], password=data["password"]).first()
    if not user:
        return jsonify(msg="Invalid creds"), 401
    
    # Store only user.id in the token
    token = create_access_token(
        identity=str(user.id),
        expires_delta=datetime.timedelta(hours=2)
    )
    return jsonify(access_token=token, role=user.role)

@app.route("/products", methods=["GET", "POST"])
@jwt_required()
def products():
    if request.method == "POST":
        data = request.json
        p = Product(
            name=data["name"],
            category=data.get("category"),
            stock=data.get("stock", 0),
            reorder_point=data.get("reorder_point", 5)
        )
        db.session.add(p)
        db.session.commit()
        return jsonify(msg="Product added"), 201

    products = Product.query.all()
    result = []
    for p in products:
        alert = p.stock < p.reorder_point
        result.append({
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "stock": p.stock,
            "reorder_point": p.reorder_point,
            "low_stock": alert
        })
    return jsonify(result)

@app.route("/suppliers", methods=["GET", "POST"])
@jwt_required()
def suppliers():
    if request.method == "POST":
        data = request.json
        s = Supplier(name=data["name"], contact=data.get("contact"))
        db.session.add(s)
        db.session.commit()
        return jsonify(msg="Supplier added"), 201

    return jsonify([
        {"id": s.id, "name": s.name, "contact": s.contact}
        for s in Supplier.query.all()
    ])

@app.route("/transactions", methods=["POST"])
@jwt_required()
def add_transaction():
    data = request.json
    t = Transaction(product_id=data["product_id"], change=data["change"])
    product = Product.query.get(data["product_id"])
    if not product:
        return jsonify(msg="Product not found"), 404
    product.stock += data["change"]
    db.session.add(t)
    db.session.commit()
    return jsonify(msg="Transaction recorded"), 201

# --- DB INIT ---
def seed():
    db.create_all()
    if not User.query.first():
        db.session.add(User(username="admin", password="admin", role="Admin"))
        db.session.add(User(username="manager", password="manager", role="Manager"))
        db.session.add(User(username="staff", password="staff", role="Staff"))
        db.session.commit()

if __name__ == "__main__":
    with app.app_context():
        seed()
    app.run(debug=True)
