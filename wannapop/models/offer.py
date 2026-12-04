from . import db
from datetime import datetime

class Offer(db.Model):
    __tablename__ = "offers"
    __table_args__ = (db.UniqueConstraint('product_id', 'buyer_id', name='uc_product_buyer'),)
    id = db.Column(db.Integer, primary_key=True, autoincrement=True )
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    offer = db.Column(db.Float, nullable=False)
    active=db.Column(db.Integer, nullable=False, default=1)
    created = db.Column(db.DateTime, default=datetime.now, nullable=False)
    
    product = db.relationship("Product", back_populates="offers", uselist=False)
    buyer = db.relationship("User", back_populates="offers",uselist=False)
    accepted_offer = db.relationship("AcceptedOffer", back_populates="offer", uselist=False)


    @property
    def is_active(self):
        if self.active:       
            return True                
        return False    
    
    # __table_args_ 
    
    # Regla de TABLA (afecta a 2 columnas): la PAREJA (product_id, buyer_id) no se puede repetir.
    # = un comprador solo puede hacer UNA oferta por producto,
    #   pero un producto puede recibir muchas ofertas y un comprador puede ofertar por muchos productos.
    # Equivale al SQL: CONSTRAINT uc_product_buyer UNIQUE (product_id, buyer_id)
    # (unique=True en cada columna sería otra cosa: cada valor único por separado)
    # el name="..." sirve en caso de que error, saber que se refiere a esta regla