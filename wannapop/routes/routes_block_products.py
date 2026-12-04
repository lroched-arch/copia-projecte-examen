from flask import Blueprint, redirect, url_for, render_template, flash, request, current_app
from flask_login import current_user, login_required
from ..models import db

from ..models.blocked_product import BlockedProduct
from ..models.product import Product
from ..models.offer import Offer
from ..forms.blocked_product_form import BlockedProductForm, UnblockedProductForm

from .helper_role import HelperRole as hr

# Blueprint
blocked_product_bp = Blueprint(
    "blocked_product_bp", __name__, template_folder="templates", static_folder="static"
)

@blocked_product_bp.route('/products/blocked/list', methods=['GET'])
@login_required
@hr.require_moderate_permission.require(http_exception=403)
def blockedProducts_list():
    blockedProducts = db.session.execute(db.select(BlockedProduct).order_by(BlockedProduct.product_id)).scalars()
    return render_template('products/blockedProduct_list.html', blockedProducts=blockedProducts)

@blocked_product_bp.route('/products/blocked/read/<int:id>',  methods=['GET'])
@login_required
def blockedProducts_read(product_id):
    blockedProduct = db.get_or_404(BlockedProduct, product_id)
    return render_template('products/product_read.html', product=blockedProduct)

@blocked_product_bp.route('/products/<product_id>/block', methods=['POST'])
@login_required
@hr.require_moderate_permission.require(http_exception=403)
def blockProduct(product_id):
    if request.method == 'POST':
        productToBlock = db.session.get(BlockedProduct, product_id)
        if(productToBlock is not None):
            flash("Error, este producto ya está bloqueado", "error")

        product = db.session.get(Product, product_id)

        if product.is_sold:
            flash("No se puede bloquear un producto vendido", "error")
            return redirect(url_for('product_bp.products_read',id=product_id))
        
        if product.offers:
            for offer in product.offers:
                db.session.delete(offer)

        form = BlockedProductForm()
        if form.validate_on_submit():
            try:
                new_blocked_product = BlockedProduct()
                form.populate_obj(new_blocked_product)

                new_blocked_product.product_id = product_id
                new_blocked_product.moderator_id = current_user.id
            
                db.session.add(new_blocked_product)
                db.session.commit()

                current_app.logger.info(f"Producto bloqueado: {new_blocked_product.product.title}")
                flash("Producto bloqueado correctamente", "success")
                return redirect(url_for('product_bp.products_read',id=product_id))
            
            except Exception as e:
                db.session.rollback()
                current_app.logger.error(f"Error al bloquear el producto: {e}")
    flash("Error al bloquear el producto", "error")
    return redirect(url_for('product_bp.products_read',id=product_id))

@blocked_product_bp.route('/products/<product_id>/unblock', methods=['POST'])
@login_required
@hr.require_moderate_permission.require(http_exception=403)
def unblockProduct(product_id):
    if request.method == 'POST':
        productToUnblock = db.session.get(BlockedProduct, product_id)
        if(productToUnblock is None):
            flash("Error, este producto no está bloqueado", "error")

        form = UnblockedProductForm()
        if form.validate_on_submit():
            try:
                db.session.delete(productToUnblock)
                db.session.commit()
                flash("Producto desbloqueado correctamente", "success")
                return redirect(url_for('product_bp.products_read',id=product_id))
            
            except Exception:
                db.session.rollback()
    flash("Error al desbloquear el producto", "error")
    return redirect(url_for('product_bp.products_read',id=product_id))
