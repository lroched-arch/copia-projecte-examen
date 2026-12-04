from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileSize, FileRequired
from wtforms import StringField, DecimalField, SelectField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange

STATUS_CHOICES=[('Como nuevo','Como nuevo'),('Bastante bien', 'Bastante bien'),
            ('Utilizado', 'Utilizado'),('Muy desgastado', 'Muy desgastado')]

class ProductForm(FlaskForm):
    title = StringField("Nombre del producto",
        validators = [DataRequired(message="El nombre es obligatorio"),
                    Length(max=255, message="El nombre no puede superar los 255 carácteres")]
    )
    
    description = TextAreaField("Descripción",
        validators = [DataRequired(message="La descripción es obligatoria")]
    )

    photo = FileField("Fotografía",
        validators = [FileRequired(message="La fotografía es obligatoria"),
                    FileSize(max_size=2 * 1024 * 1024, message="El archivo (fotografía) no puede superar los 2MB")]
    )

    price = DecimalField("Precio", places=2,
        validators = [DataRequired(message="El precio es obligatorio"),
                    NumberRange(min=0.01, message="El precio debe ser un número positivo")]
    )

    category_id = SelectField("Categoría", 
        validators = [DataRequired(message="Debe seleccionar una categoría")]
    )

    status= SelectField("Estado del producto", choices=STATUS_CHOICES,default='Como nuevo')
    
    submit = SubmitField("Crear")

class ProductUpdateForm(FlaskForm):
    title = StringField("Nombre del producto",
        validators = [DataRequired(message="El nombre es obligatorio"),
                    Length(max=255, message="El nombre no puede superar los 255 carácteres")]
    )
    
    description = StringField("Descripción",
        validators = [DataRequired(message="La descripción es obligatoria")]
    )

    photo = FileField("Fotografía",
        validators = [FileSize(max_size=2 * 1024 * 1024, message="El archivo (fotografía) no puede superar los 2MB")]
    )

    price = DecimalField("Precio", places=2,
        validators = [DataRequired(message="El precio es obligatorio"),
                    NumberRange(min=0.01, message="El precio debe ser un número positivo")]
    )

    category_id = SelectField("Categoría", 
        validators = [DataRequired(message="Debe seleccionar una categoría")]
    )

    status= SelectField("Estado del producto", choices=STATUS_CHOICES, default='Como nuevo')
    
    submit = SubmitField("Crear")