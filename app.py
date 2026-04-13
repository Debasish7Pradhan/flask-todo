from flask import Flask, render_template, flash, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, login_required, logout_user, current_user, LoginManager
from sqlalchemy.sql import func
from werkzeug.security import generate_password_hash, check_password_hash
from os import path

# --- Flask setup ---
app = Flask(__name__)
app.secret_key = "BABLUTHEDON"
DB_NAME = "database.db"
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_NAME}"

db = SQLAlchemy(app)

# --- Models ---
class User(db.Model, UserMixin):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    tasks = db.relationship("Task", backref="user", lazy=True)

class Task(db.Model):
    __tablename__ = "tasks"
    id = db.Column(db.Integer, primary_key=True)
    task = db.Column(db.String(100000), nullable=False)
    date = db.Column(db.DateTime(timezone=True), default=func.now())
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))

# --- Routes ---
@app.route("/")
def home():
    return "<h1>Welcome!</h1><a href='/login'>Login</a> | <a href='/sign-up'>Sign Up</a>"

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user, remember=True)
            flash("Logged in successfully", category="success")
            return redirect(url_for("ToDo"))
        elif user:
            flash("Incorrect password", category="danger")
        else:
            flash("Email doesn't exist", category="danger")

    return render_template("login.html")

@app.route("/sign-up", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form.get("email")
        name = request.form.get("full_name")
        password1 = request.form.get("password1")
        password2 = request.form.get("password2")

        user = User.query.filter_by(email=email).first()
        if user:
            flash("Email already exists", category="danger")
        elif not email or not name or not password1 or not password2:
            flash("Fields cannot be empty", category="danger")
        elif password1 != password2:
            flash("Passwords don't match", category="danger")
        else:
            new_user = User(
                email=email,
                name=name,
                password=generate_password_hash(password1, method="pbkdf2:sha256")
            )
            db.session.add(new_user)
            db.session.commit()
            flash("Account created successfully!", category="success")
            return redirect(url_for("login"))

    return render_template("signup.html")

@app.route("/To-do")
@login_required
def ToDo():
    return render_template("index.html", user=current_user)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

# --- Login Manager ---
login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)

@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id))

# --- Database creation ---
def create_database():
    if not path.exists(DB_NAME):
        with app.app_context():
            db.create_all()
            print("Database created!")

# --- Run app ---
if __name__ == "__main__":
    create_database()
    app.run(debug=False)
