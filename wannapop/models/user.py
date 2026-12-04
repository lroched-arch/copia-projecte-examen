from datetime import datetime
from . import db
from flask_login import UserMixin


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    email = db.Column(db.String, nullable=False, unique=True)
    password = db.Column(db.String, nullable=False)
    avatar = db.Column(db.String, nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=False)
    created = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated = db.Column(db.DateTime, default=datetime.now, nullable=False)
    email_token = db.Column(db.String, nullable=True)
    verified = db.Column(db.Integer, default=0, nullable=False)
    type = db.Column(db.String, nullable=True)
    
    role = db.relationship("Role", back_populates="users", uselist=False)
    products = db.relationship("Product", back_populates="seller", uselist=True)

    blockedProducts = db.relationship("BlockedProduct", back_populates="moderator", uselist=True)

    offers = db.relationship("Offer", back_populates="buyer", uselist=True)
    
    def get_id(self):
        return self.email
