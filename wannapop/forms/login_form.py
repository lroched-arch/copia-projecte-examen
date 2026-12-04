from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email


class LoginForm(FlaskForm):
    email = EmailField("Email",
        validators = [DataRequired(message="El email es obligatorio"), Email(message="El email no es válido")]
    )
    
    password = PasswordField("Contraseña",
        validators = [DataRequired(message="La contraseña es obligatoria")]
    )

    submit = SubmitField("LOGIN")
