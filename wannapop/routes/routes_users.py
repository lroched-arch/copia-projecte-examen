from flask import Blueprint, redirect, url_for, render_template, flash, request, abort, current_app
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
from werkzeug.datastructures import FileStorage
import os
from datetime import datetime

from ..models.user import db, User
from ..models.role import Role
from ..models.blocked_users import BlockedUser
from ..forms.user_form import UserForm, UserUpdateForm
from ..forms.blocked_user_form import BlockedUserForm, UnBlockedUserForm
from ..forms.delete_form import DeleteForm
from .helper_role import HelperRole as hr

# Blueprint
user_bp = Blueprint(
    "user_bp", __name__, template_folder="templates", static_folder="static"
)


@user_bp.route('/users/list', methods=['GET'])
@login_required
@hr.require_view_permission.require(http_exception=403)
def users_list():
    users = db.session.execute(db.select(User).order_by(User.name)).scalars().all()
    return render_template('users/users_list.html', users=users)

@user_bp.route('/users/read/<int:id>', methods=['GET'])
@login_required
def users_read(id):
    form_blocked=BlockedUserForm()
    form_unblocked=UnBlockedUserForm()
    
    bloqueado=db.session.get(BlockedUser, id)
    
    user = db.get_or_404(User, id)
    return render_template('users/user_read.html', user_id=id, user=user, form_blocked=form_blocked, form_unblocked=form_unblocked, bloqueado=bloqueado)


#CREATE USER
@user_bp.route('/users/create', methods = ['POST', 'GET'])
@login_required
@hr.require_admin_role.require(http_exception=403)
def users_create(): 
    form = UserForm()
    roles = db.session.execute(db.select(Role).order_by(Role.name)).scalars().all()
    form.role_id.choices=[(rol.id, rol.name) for rol in roles]

    if request.method == 'GET':
        # Mostrar formulari buit#
        return render_template('users/user_create.html', form=form)

    elif request.method == 'POST':
        if form.validate_on_submit():
            new_user = User()
            form.populate_obj(new_user)

            hash_password=generate_password_hash(new_user.password)
            new_user.password=hash_password

            #Agafar el fitxer i netejar-ne el nom
            avatar_file=form.avatar.data
            file_name=secure_filename(avatar_file.filename)
            #guradar fitxer a la ruta
            avatar_path = os.path.join(current_app.root_path, 'static', 'uploads', 'avatars', file_name)
            
            new_user.avatar=f"uploads/avatars/{file_name}"

            #controlar qui pot o no indicar tipus d'usuario i que el camp no estigui buit en cas de 'wanner'
            if int(form.role_id.data)!=1:
                new_user.type=None
                flash('Los roles Admin y Moderator no pueden tener tipo de usuario', 'error')
            elif not form.type.data:
                flash('Es obligatorio escoger un tipo de usuario','error')
                return render_template('users/user_create.html', form=form)
            
            try:
                db.session.add(new_user)
                db.session.commit()
                avatar_file.save(avatar_path)
                current_app.logger.info(f"Usuari creat: {new_user.name}")
                #missatge d'èxit
                flash("Usuario creado correctamente", "success")
                
                
                # Post/Redirect/Get
                return redirect(url_for('user_bp.users_list'))
            except IntegrityError:
                db.session.rollback()
                flash("Ya existe un usuario con este nombre o email", "error")
                return render_template('users/user_create.html', form=form)
    else:
        abort(404)


#DELETE USER

@user_bp.route('/users/delete/<int:id>',methods = ['GET', 'POST'])
@login_required
@hr.require_admin_role.require(http_exception=403)
def users_delete(id):
    # select amb 1 resultat
    user = db.get_or_404(User, id)
    
    if current_user.id == user.id:
        flash("No puedes eliminarte a ti mismo", "error")
        return redirect(url_for('user_bp.users_list'))
    elif user.role.id == 3:
        flash("Un administrador no puede eliminar otro administrador", "error")
        return redirect(url_for('user_bp.users_list'))
    else:
        form = DeleteForm()
        if request.method == 'GET':
            # Mostrar formulari buit#
            return render_template('users/user_delete.html', user=user, form=form)
        elif request.method == 'POST':
            if form.validate_on_submit(): # si s'ha fet submit al formulari
                try:
                    bloqueado=db.session.get(BlockedUser, user.id)
                    if bloqueado:
                        db.session.delete(bloqueado)
                    # delete!
                    db.session.delete(user)
                    db.session.commit()
                    flash("Usuario eliminado correctamente", "success")

                    return redirect(url_for('user_bp.users_list'))
                except IntegrityError:
                    db.session.rollback()
                    flash("No se ha podido eliminar el usuario", "error")
                    return render_template('users/user_delete.html', user = user, form = form)
        return render_template('users/user_delete.html', user=user, form=form)
                
    


@user_bp.route('/users/update/<int:id>',methods = ['GET', 'POST'])
@login_required
@hr.require_admin_role.require(http_exception=403)
def users_update(id):
    # select amb 1 resultat
    user = db.get_or_404(User, id)
    if current_user.id == user.id:
        flash("No puedes editar tu perfil", "error")
        return redirect(url_for('user_bp.users_list'))
    elif user.role.id == 3:
        flash("Un administrador no puede editar otro administrador", "error")
        return redirect(url_for('user_bp.users_list'))
    else:   
        form = UserUpdateForm(obj=user)
        roles = db.session.execute(db.select(Role).order_by(Role.name)).scalars().all()
        form.role_id.choices=[(rol.id, rol.name) for rol in roles]
        
        if request.method == 'GET':
            return render_template('users/user_update.html', user=user, form=form)
        
        elif request.method == 'POST':
            if form.validate_on_submit(): # si s'ha fet submit al formulari
                try:
                    user.name = form.name.data
                    user.email = form.email.data

                    if user.role_id != 1:
                        user.role_id = int(form.role_id.data)

                    if user.role_id != 1:
                        user.type = None
                    elif not form.type.data:
                        flash('Es obligatorio escoger un tipo de usuario', 'error')
                        return render_template('users/user_update.html', user=user, form=form)
                    else:
                        user.type = form.type.data

                    if isinstance(form.avatar.data, FileStorage):
                        #Agafar el fitxer i netejar-ne el nom
                        avatar_file=form.avatar.data
                        file_name=secure_filename(avatar_file.filename)
                        #guradar fitxer a la ruta
                        avatar_path = os.path.join(current_app.root_path, 'static', 'uploads', 'avatars', file_name)
                        avatar_file.save(avatar_path)
                        avatar_route=f'uploads/avatars/{file_name}'
                        user.avatar=avatar_route
                    user.updated=datetime.now()
                    db.session.commit()
                    flash("Usuario actualizado correctamente", "success")

                    return redirect(url_for('user_bp.users_list'))
                except IntegrityError:
                    db.session.rollback()
                    flash("No se ha podido actualizar el usuario", "error")
                    return render_template('users/user_update.html', user = user, form = form)
                
            return render_template('users/user_update.html', user=user, form=form)
            

