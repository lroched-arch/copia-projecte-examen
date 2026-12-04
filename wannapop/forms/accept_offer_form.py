from flask_wtf import FlaskForm
from wtforms import SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length

class AcceptOfferForm(FlaskForm):
    instructions= TextAreaField("Instrucciones", 
                        validators = [DataRequired(message="Las instrucciones son obligatorias"),
                    Length(max=255, message="Las instrucciones no pueden superar los 255 caracteres"),])
    submit = SubmitField("ACEPTAR")
    
class DeleteAcceptForm(FlaskForm):
    submit = SubmitField("DECLINAR OFERTA")
    
