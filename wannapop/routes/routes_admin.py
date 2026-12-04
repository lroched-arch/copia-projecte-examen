from flask import Blueprint, redirect, url_for, render_template, flash, request, current_app
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError
from .helper_role import HelperRole as hr
from ..models import db

from ..models.blocked_users import BlockedUser
from ..models.blocked_product import BlockedProduct
from ..models.user import User
from ..models.product import Product
from ..forms.blocked_user_form import UnBlockedUserForm
from ..forms.blocked_product_form import UnblockedProductForm

from ..forms.admin_form import UnblockUsersAdminForm, UnblockProductsAdminForm 

# Blueprint
admin_bp = Blueprint(
    "admin_bp", __name__, template_folder="templates", static_folder="static"
)

@admin_bp.route('/admin/list', methods=['GET'])
@login_required
@hr.require_moderate_permission.require(http_exception=403)
def items_list():
    formUnblockUser=UnblockUsersAdminForm()
    formUnblockProduct=UnblockProductsAdminForm()
    blockedUsers = db.session.execute(db.select(BlockedUser).order_by(BlockedUser.user_id)).scalars()
    blockedProducts = db.session.execute(db.select(BlockedProduct).order_by(BlockedProduct.product_id)).scalars()
    return render_template('admin/admin.html', blockedProducts=blockedProducts, blockedUsers=blockedUsers, formUnblockUser=formUnblockUser, formUnblockProduct=formUnblockProduct)

#USER
@admin_bp.route('/admin/user/read/<int:user_id>',  methods=['GET'])
@login_required
def blockedUser_read(user_id):
    blockedUser = db.get_or_404(BlockedUser, user_id)
    return render_template('users/user_read.html', user=blockedUser)


@admin_bp.route('/admin/user/unblock', methods=['POST'])     
@login_required
@hr.require_moderate_permission.require(http_exception=403)
def unblockUser():
    form = UnblockUsersAdminForm()
    userIdList = request.form.getlist('user_to_unblock_id')

    if form.validate_on_submit():
        if not userIdList:
            flash("No has seleccionado ningún usuario", "error")
            return redirect(url_for('admin_bp.items_list'))
        
        errores = 0
        for id in userIdList:
            blockedUser = db.session.get(BlockedUser, id)
            if blockedUser is None:
                errores += 1
                continue
            try:
                db.session.delete(blockedUser)
                db.session.commit()
            except Exception:
                db.session.rollback()
                errores += 1

        if errores:
            flash(f"Error al desbloquear {errores} usuarios", "error")
        else:
            flash(f"Usuarios desbloqueados correctamente", "success")
    else:
        flash("Error de formulario", "error")

    return redirect(url_for('admin_bp.items_list'))

#PRODUCT
@admin_bp.route('/admin/product/read',  methods=['GET'])
@login_required
def blockedProducts_read(product_id):
    blockedProduct = db.get_or_404(BlockedProduct, product_id)
    return render_template('products/products_read.html', product=blockedProduct)

@admin_bp.route('/admin/product/unblock', methods=['POST'])
@login_required
@hr.require_moderate_permission.require(http_exception=403)
def unblockProduct():
    form = UnblockProductsAdminForm()
    productIdList = request.form.getlist('product_to_unblock_id')

    if form.validate_on_submit():
        if not productIdList:
            flash("No has seleccionado ningún producto", "error")
            return redirect(url_for('admin_bp.items_list'))

        errores = 0
        for id in productIdList:
            blockedProduct= db.session.get(BlockedProduct, id)            
            if blockedProduct is None:
                errores += 1
                continue
            try:
                db.session.delete(blockedProduct)
                db.session.commit()
            except Exception:
                db.session.rollback()
                errores += 1

        if errores:
            flash(f"Error al desbloquear {errores} productos", "error")
        else:
            flash(f"Productos desbloqueados correctamente", "success")
    else:
        flash("No se ha seleccionado ningun producto", "error")
    return redirect(url_for('admin_bp.items_list'))