from datetime import datetime
from . import db

class BlockedUser(db.Model):
    __tablename__="blocked_users"
    user_id=db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True, autoincrement=False)
    moderator_id=db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    reason=db.Column(db.String, nullable=False)
    created = db.Column(db.DateTime, default=datetime.now, nullable=False)

    user = db.relationship("User", foreign_keys=[user_id], backref=db.backref("blocked", uselist=False))
    


