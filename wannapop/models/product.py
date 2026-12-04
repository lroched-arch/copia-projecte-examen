from . import db
from datetime import datetime

class Product(db.Model):
    __tablename__ = "products"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    description = db.Column(db.String, nullable=False)
    photo = db.Column(db.String, nullable=False)
    price = db.Column(db.Float, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated = db.Column(db.DateTime, default=datetime.now, nullable=False)
    status = db.Column(db.String, default="Como nuevo", nullable=False)

    seller = db.relationship("User", back_populates="products", uselist=False)
    category = db.relationship("Category", back_populates="products", uselist = False)

    blockedProduct = db.relationship("BlockedProduct", backref="product", uselist=False)
    
    offers = db.relationship("Offer", back_populates="product", uselist=True )
    
    @property
    def is_sold(self):
        for offer in self.offers:          
            if offer.accepted_offer:       
                return True                
        return False                       