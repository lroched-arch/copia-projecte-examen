from . import db
from datetime import datetime

class BlockedProduct(db.Model):
    __tablename__ = "blocked_products"
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), primary_key=True, nullable=False)
    moderator_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    reason = db.Column(db.String, nullable=False)
    created = db.Column(db.DateTime, default=datetime.now, nullable=False)

    moderator = db.relationship("User", back_populates="blockedProducts", uselist=False)
    
    