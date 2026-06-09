from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    histories = db.relationship("UserHistory", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class UserHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    recipe_id = db.Column(db.String(50), nullable=True)
    recipe_name = db.Column(db.String(200), nullable=False)
    searched_ingredients = db.Column(db.Text, nullable=True)

    recipe_image = db.Column(db.Text, nullable=True)
    recipe_url = db.Column(db.Text, nullable=True)
    youtube_search = db.Column(db.Text, nullable=True)

    saved_at = db.Column(db.DateTime, default=datetime.utcnow)