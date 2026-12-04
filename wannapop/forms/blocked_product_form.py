from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired

class BlockedProductForm(FlaskForm):
    reason = StringField("Motivo",
        validators = [DataRequired(message="El motivo de bloqueo es obligatorio")]
    )
        
    submit = SubmitField("Bloquear")

class UnblockedProductForm(FlaskForm):
    submit = SubmitField("Desbloquear")