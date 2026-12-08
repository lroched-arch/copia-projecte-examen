from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileSize, FileRequired
from wtforms import StringField, EmailField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, Email, EqualTo
from wtforms.fields import SelectField

TYPE_CHOICES=[('','Escoge un tipo de usuario'),('Amateur','Amateur'),('Profesional', 'Profesional')]

class UserForm(FlaskForm):
    name = StringField("Nombre",
        validators = [DataRequired(message="El nombre es obligatorio"),
                    Length(max=255, message="El nombre no puede superar los 255 caracteres"),]
    )
    
    email=EmailField("Email",
        validators = [DataRequired(message="El email es obligatorio"),
                    Email(message="El email no es válido")]
    )
    
    password = PasswordField("Contraseña",
        validators = [DataRequired(message="La contraseña es obligatoria"), 
                     Length(min=6, message="La contraseña ha de tener 6 caracteres como mínimo"),]
    )
    password2 = PasswordField("Repite la contraseña",
        validators = [DataRequired(message="Debes repetir la contraseña"), 
                     EqualTo("password", message="Las contraseñas no coinciden"),]
    )

    role_id= SelectField("Rol", validators = [DataRequired()] )
    
    avatar = FileField("Avatar",
        validators = [FileRequired(message="El avatar es obligatorio"),
            FileSize(max_size=2 * 1024 * 1024, message="El avatar no puede superar los 2MB"),]
    )

    type= SelectField("Tipo de usuario", choices=TYPE_CHOICES, default=None)

    
    submit = SubmitField("Crear")
    
class UserUpdateForm(FlaskForm):
    name = StringField("Nombre",
        validators = [DataRequired(message="El nombre es obligatorio"),
                    Length(max=255, message="El nombre no puede superar los 255 caracteres"),]
    )
    
    email=EmailField("Email",
        validators = [DataRequired(message="El email es obligatorio"),
                    Email(message="El email no es válido")]
    )
    role_id= SelectField("Rol", validators = [DataRequired()] )
    
    avatar = FileField("Avatar",
        validators = [
            FileSize(max_size=2 * 1024 * 1024, message="El avatar no puede superar los 2MB"),]
    )

    type= SelectField("Tipo de usuario", choices=TYPE_CHOICES, default=None)

    
    submit = SubmitField("Actualizar")
    
class ProfileUpdate(FlaskForm):
    name = StringField("Editar nombre")
    avatar = FileField("Editar Avatar")
    email = EmailField("Editar email")
    type= SelectField("Tipo de usuario", choices=TYPE_CHOICES, default=None)

    submit = SubmitField("Confirmar cambios")
    
    
class ChangePasswordForm(FlaskForm):
    current_password = PasswordField("Contraseña",
        validators = [DataRequired(message="La contraseña es obligatoria")])
    
    new_password = PasswordField("Nueva contraseña",
        validators = [DataRequired(message="La contraseña es obligatoria"), 
                     Length(min=6, message="La contraseña ha de tener 6 caracteres como mínimo"),]
    )
    new_password2 = PasswordField("Repite la nueva contraseña",
        validators = [DataRequired(message="Debes repetir la contraseña"), 
                     EqualTo("new_password", message="Las contraseñas no coinciden"),]
    )
    
    submit = SubmitField("Actualizar")