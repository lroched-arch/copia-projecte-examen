from flask import Blueprint, redirect, url_for, render_template, flash, request, abort, current_app
from flask_login import current_user, login_required
from ..models.product import Product
from ..models.user import User
from ..models.offer import Offer
from ..models.accepted_offer import AcceptedOffer
from ..models.blocked_product import BlockedProduct
from ..models import db
from ..forms.user_form import ProfileUpdate
from .helper_role import HelperRole as hr
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage
import os
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from .. import mail_manager
import secrets

# Blueprint
profile_bp = Blueprint(
    "profile_bp", __name__, template_folder="templates/admin", static_folder="static"
)

@profile_bp.route('/profile', methods = ['GET', 'POST'])
@login_required
@hr.require_view_permission.require(http_exception=403)
def profile_user():
    products=db.session.query(Product).all()
    total_sales=db.session.execute(db.select(db.func.sum(Offer.offer)).join(Offer.product).where(Product.seller_id==current_user.id, Offer.accepted_offer != None)).scalar_one_or_none()
    total_purchases=db.session.execute(db.select(db.func.sum(Offer.offer)).where(Offer.buyer_id==current_user.id, Offer.accepted_offer != None)).scalar_one_or_none()

    if total_sales == None:
        total_sales = 0
    else:
        total_sales = total_sales

    if total_purchases == None:
        total_purchases = 0
    else:
        total_purchases = total_sales
    
    balance = total_sales - total_purchases
    form=ProfileUpdate()

    if request.method == 'POST':
        if form.validate_on_submit():
            canvis = False
            canviEmail = False

            #Canvi de nom
            if form.name.data is not None and form.name.data != "" and form.name.data != current_user.name:
                current_user.name=form.name.data
                canvis = True

            #Canvi de rol
            if current_user.role.name == "wanner" and form.type.data:
                current_user.type = form.type.data
                canvis = True

            #Canvi d'avatar
            #Agafar el fitxer i netejar-ne el nom
            avatar_file = form.avatar.data
            if isinstance(avatar_file, FileStorage) and avatar_file.filename:
                file_name=secure_filename(avatar_file.filename)
                #guradar fitxer a la ruta
                avatar_path = os.path.join(current_app.root_path, 'static', 'uploads', 'avatars', file_name)
                avatar_file.save(avatar_path)
                avatar_route=f'uploads/avatars/{file_name}'
                current_user.avatar=avatar_route
                canvis = True

            #Canvi d'email
            if form.email.data is not None and form.email.data != "" and form.email.data != current_user.email:
                current_user.email = form.email.data
                current_user.verified = 0
                token = secrets.token_urlsafe(20)
                current_user.email_token = token
                canviEmail = True
                canvis = True

            if canvis:
                try:
                    current_user.updated=datetime.now()
                    db.session.commit()
                    flash("Usuario actualizado correctamente", "success")

                    if canviEmail:
                        mail_manager.send_verify_msg(current_user)
                        flash("Email actualizado correctamente. Verificalo para volver a iniciar sesión", "success")
                    return redirect(url_for('profile_bp.profile_user'))
                except IntegrityError:
                    db.session.rollback()
                    flash(f"No se ha podido actualizar el perfil", "error")

        flash(f"No hay cambios", "error")                    
    return render_template('profile/profile.html', products=products, form=form, total_sales=total_sales, total_purchases=total_purchases, balance=balance)
