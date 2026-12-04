from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import current_user, login_required
from ..forms.contact_form import ContactForm
from .. import mail_manager as mail
# Blueprint
main_bp = Blueprint(
    "main_bp", __name__, template_folder="templates", static_folder="static"
)

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/contact', methods=["GET", "POST"])
@login_required
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        msg = form.msg.data
        mail.send_contact_msg(current_user, msg)
        flash("Mensaje enviado correctamente", "success")
        return redirect(url_for('main_bp.index'))
    
    return render_template('contact.html', form = form)

