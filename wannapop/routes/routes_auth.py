from flask import Blueprint, redirect, render_template, url_for, flash, request, abort, current_app
from flask_login import current_user, login_user, logout_user, login_required
from .. import mail_manager
from .. import login_manager
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
from sqlalchemy.exc import IntegrityError
from .helper_role import HelperRole 
import secrets
import os
from ..models import db
from ..models.user import User
from ..models.role import Role
from ..forms.user_form import UserForm, ChangePasswordForm
from ..forms.login_form import LoginForm
from ..forms.resend_form import ResendForm

# Blueprint
auth_bp = Blueprint(
    "auth_bp", __name__, template_folder="templates", static_folder="static"
)

#REGISTER USER
@auth_bp.route('/register', methods = ['POST', 'GET'])
def register_create():
    form = UserForm()
    # Como compartimos el formulario de Usuario con el de Registro, quitamos el campo aqui para que no nos lo pida en el form
    del form.role_id
    del form.type

    if request.method == 'GET':
        # Mostrar formulari buit#
        return render_template('auth/register.html', form=form)

    elif request.method == 'POST':
        if form.validate_on_submit():
            new_register = User()
            form.populate_obj(new_register)

            hash_password=generate_password_hash(new_register.password)
            new_register.password=hash_password
            
            #Agafar el fitxer i netejar-ne el nom
            avatar_file=form.avatar.data
            file_name=secure_filename(avatar_file.filename)
            #guradar fitxer a la ruta
            avatar_path = os.path.join(current_app.root_path, 'static', 'uploads', 'avatars', file_name)
            
            new_register.avatar=f"uploads/avatars/{file_name}"
            rol_wanner = db.session.execute(db.select(Role).filter(Role.name == "wanner")).scalar_one_or_none()
            new_register.role_id=rol_wanner.id

            token = secrets.token_urlsafe(20)
            new_register.email_token = token
        
            try:
                db.session.add(new_register)
                db.session.commit()
                avatar_file.save(avatar_path)
                current_app.logger.info(f"Usuari creat: {new_register.name}")
                current_app.logger.info(f"Registro creado: {new_register.name}")

                ##enviar correo con token para verificar el usuario
                #verify_url = url_for('auth_bp.verify', id=new_register.id, token=new_register.email_token, _external=True)
                #verify_url = url_for('auth_bp.verificar', user_id=new_register.id, email_token=new_register.email_token, _external=True)
                #mail_manager.send_verify_msg(new_register, verify_url)

                mail_manager.send_verify_msg(new_register)

                #missatge d'èxit
                flash("Registro creado correctamente", "success")
                
                # Post/Redirect/Get
                return redirect(url_for('auth_bp.login'))
            except IntegrityError:
                db.session.rollback()
                flash("Ya existe un usuario con este nombre o email", "error")
                return render_template('auth/register.html', form=form)
        flash("Error en el form", "error")
        
        return render_template('auth/register.html', form=form)
    else:
        abort(404)

@auth_bp.route('/login', methods = ['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main_bp.index'))

    form = LoginForm()
    
    if request.method == 'POST':
        if form.validate_on_submit():
            email = form.email.data
            password = form.password.data
            user = load_user(email)

            if user and check_password_hash(user.password, password):
                if user.verified == 0:
                    
                    flash(f"Usuario no verificado. Haz click en el enlace para reenviar correo de verificación", "error")
                    return render_template('auth/login.html', form=form, no_verified=True)
                
                login_user(user)
                HelperRole.notify_identity_changed()
                current_app.logger.info(f"Login de usuario {user.email}")
                flash(f"Bienvenid@ {current_user.name}!", "success")
                return redirect(url_for('main_bp.index'))
    
            current_app.logger.warning(f"Error de login de usuario {email}")
            flash("No se ha encontrado ningún usuario con estas credenciales", "error")
    
    return render_template('auth/login.html', form=form)

@auth_bp.route('/logout')
def logout():
    logout_user()
    flash("Sesión cerrada", "success")
    return redirect(url_for('main_bp.index'))

@auth_bp.route('/verify/<int:user_id>/<email_token>', methods = ['GET'])
def verificar(user_id, email_token):
    #Comprovar que existeix el registre de BD amb el mateix id i token
    user_with_token = db.session.execute(db.select(User).where(User.id == user_id, User.email_token == email_token)).scalar_one_or_none()

    #En cas de trobar la coincidència, desem el camp verified amb valor CERT i esborrem el token de la base de dades 
    if user_with_token is not None:
        user_with_token.verified = 1
        user_with_token.email_token = None
        db.session.commit()
        flash("Usuario verificado correctamente","success")
        return redirect(url_for('auth_bp.login'))
    else:
        flash("Error, el usuario no existe o ya ha sido verificado","error")
        return redirect(url_for('main_bp.index'))

@login_manager.user_loader
def load_user(email):
    if email is not None:
        user_or_none = db.session.query(User).filter(User.email == email).one_or_none()
        return user_or_none
    return None

@login_manager.unauthorized_handler
def unauthorize():
    return redirect(url_for('auth_bp.login'))

@auth_bp.route('/resend', methods=['GET', 'POST'])
def resend():
    if current_user.is_authenticated:
        return redirect(url_for('main_bp.index'))
    form=ResendForm()

    if request.method=='GET':
        return render_template('auth/resend.html', form=form)

    if request.method=='POST':
        if form.validate_on_submit():
            email=form.email.data
            user=db.session.query(User).filter(User.email==email).one_or_none()
            if user is None:
                flash ("Este correo no está registrado. Regístrate para acceder a Wannapop","error")
                return redirect(url_for('auth_bp.register_create'))
            
            elif user.verified==1:
                flash("Este correo ya está verificado", "error")
                return redirect(url_for('auth_bp.login'))

            else:
                token = secrets.token_urlsafe(20)
                user.email_token = token
                email=form.email.data
                
                db.session.add(user)
                db.session.commit()
                mail_manager.send_verify_msg(user)

                flash("Correo de verificación enviado correctamente", "success")
                return redirect(url_for('auth_bp.login'))

        flash("No se ha podido enviar el correo de verificación", "error")
        return render_template("auth/resend.html", form=form)
    
@auth_bp.route('/password', methods=['POST', 'GET'])
@login_required
def update_password():
    form=ChangePasswordForm()
    
    if form.validate_on_submit():
        check_password=check_password_hash(current_user.password, form.current_password.data)
        if not check_password:
            flash('La contraseña actual es incorrecta', 'danger')
            return render_template('auth/cambio_password.html', form=form)
        
        current_user.password = generate_password_hash(form.new_password.data)
        db.session.commit()
        flash('Contraseña actualizada correctamente', 'success')
        return redirect(url_for('main_bp.index'))
    
    return render_template('auth/cambio_password.html', form=form)
        


