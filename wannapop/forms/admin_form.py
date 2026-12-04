from flask_wtf import FlaskForm
from wtforms import SubmitField, FieldList, IntegerField

class UnblockUsersAdminForm(FlaskForm):
    checkList = FieldList(IntegerField("user_to_unblock_id"))
    submit = SubmitField("Desbloquear")

class UnblockProductsAdminForm(FlaskForm):
    checkList = FieldList(IntegerField("product_to_unblock_id"))
    submit = SubmitField("Desbloquear")