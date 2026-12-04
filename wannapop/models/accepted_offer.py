from . import db
from datetime import datetime

class AcceptedOffer(db.Model):
    __tablename__ = "accepted_offers"
    offer_id=db.Column(db.Integer, db.ForeignKey("offers.id"),primary_key=True )
    instructions=db.Column(db.String, nullable=False)
    created = db.Column(db.DateTime, default=datetime.now, nullable=False)
    
    offer=db.relationship("Offer", back_populates="accepted_offer", uselist=False)
    