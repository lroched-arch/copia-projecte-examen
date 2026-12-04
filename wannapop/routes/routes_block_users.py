from ..models.user import db, User
from ..models.blocked_users import BlockedUser
from flask import Blueprint, flash, redirect, url_for
from flask_login import current_user, login_required
from ..forms.blocked_user_form import BlockedUserForm, UnBlockedUserForm
from sqlalchemy.exc import IntegrityError
from .helper_role import HelperRole as hr

# Blueprint
blocked_user_bp = Blueprint(
    "blocked_user_bp", __name__, template_folder="templates", static_folder="static"
)

@blocked_user_bp.route('/users/<int:user_id>/block', methods=['POST'])
@login_required
@hr.require_moderate_permission.require(http_exception=403)
def blocked_user(user_id):
    user = db.get_or_404(User, user_id)
    form = BlockedUserForm()
    bloqueado = db.session.get(BlockedUser, user_id)
    rol_moderator = current_user.role.id

    if rol_moderator not in (2, 3):
        flash("No tienes permisos para bloquear usuarios", "error")

    elif user.role.id != 1:
        flash(f"{user.name} no es wanner: solo se pueden bloquear usuarios wanner", "error")

    elif bloqueado is not None:
        flash(f"{user.name} ya está bloqueado", "error")

    elif not form.validate_on_submit():
        flash("Tienes que indicar el motivo del bloqueo", "error")

    else:
        blocked = BlockedUser()
        blocked.user_id = user_id
        blocked.reason = form.reason.data
        blocked.moderator_id = current_user.id

        try:
            db.session.add(blocked)
            #si l'usuari té productes sense oferta acceptada, s'esborren
            for oferta in user.offers:
                if oferta.accepted_offer==None:
                    db.session.delete(oferta)
            db.session.commit()
            flash(f"{user.name} ha sido bloqueado", "success")
        except IntegrityError:
            db.session.rollback()
            flash("No se ha podido bloquear el usuario", "error")

    return redirect(url_for('user_bp.users_read', id=user_id))

@blocked_user_bp.route('/users/<int:user_id>/unblock', methods=['POST'])     
@login_required
@hr.require_moderate_permission.require(http_exception=403)
def unblocked_user(user_id):
    user = db.get_or_404(User, user_id)
    bloqueado=db.session.get(BlockedUser, user_id)
    form=UnBlockedUserForm()
    rol_moderator=current_user.role.id
    
    if bloqueado==None:
        flash(f"{user.name} no está bloqueado", "error")
        
    else:
        if (rol_moderator==2 or rol_moderator== 3) and form.validate_on_submit():
            try:
                # delete!
                db.session.delete(bloqueado)
                db.session.commit()
                flash("Usuario desbloqueado correctamente", "success")

            except IntegrityError:
                db.session.rollback()
                flash("No se ha podido desbloquear el usuario", "error")
                
    return redirect(url_for('user_bp.users_read', id=user_id, bloqueado=bloqueado))
            
    
        


    


                  