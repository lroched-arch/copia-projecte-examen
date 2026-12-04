from flask_wtf import FlaskForm
from wtforms import SubmitField, StringField
from wtforms.validators import DataRequired, Length

class BlockedUserForm(FlaskForm):
    reason= StringField("Motivo", 
                        validators = [DataRequired(message="El nombre es obligatorio"),
                    Length(max=255, message="El nombre no puede superar los 255 caracteres"),])
    submit = SubmitField()
    
class UnBlockedUserForm(FlaskForm):
    submit = SubmitField()