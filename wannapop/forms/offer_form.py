from flask_wtf import FlaskForm
from wtforms import DecimalField, SubmitField
from wtforms.validators import DataRequired, NumberRange

class OfferForm(FlaskForm):
    offer = DecimalField("Oferta", places=2,
        validators = [DataRequired(message="El precio de la oferta es obligatorio"),
                    NumberRange(min=0.01, message="El precio de la oferta debe ser un número positivo")]
    )

    submit = SubmitField("ACEPTAR")

class DeleteOfferForm(FlaskForm):
    submit = SubmitField("ELIMINAR")