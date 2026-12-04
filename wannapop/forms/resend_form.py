from flask_wtf import FlaskForm
from wtforms import EmailField, SubmitField
from wtforms.validators import DataRequired, Email

class ResendForm(FlaskForm):
    email=EmailField("Email",
            validators = [DataRequired(message="El email es obligatorio"),
                        Email(message="El email no es válido")]
        )
    submit = SubmitField("Reenviar enlace")