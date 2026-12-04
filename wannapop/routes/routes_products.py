from flask import Blueprint, redirect, url_for, render_template, flash, request, abort, current_app
from flask_login import current_user, login_required
from sqlalchemy import or_
from datetime import datetime
from werkzeug.utils import secure_filename
import os

from ..models.product import db, Product
from ..models.category import Category
from ..models.offer import Offer
from ..models.accepted_offer import AcceptedOffer
from ..models.blocked_product import BlockedProduct
from ..models.blocked_users import BlockedUser
from ..forms.product_form import ProductForm, ProductUpdateForm
from ..forms.delete_form import DeleteForm
from ..forms.blocked_product_form import BlockedProductForm, UnblockedProductForm
from ..forms.offer_form import OfferForm

from .helper_role import HelperRole as hr

# Blueprint
product_bp = Blueprint(
    "product_bp", __name__, template_folder="templates", static_folder="static"
)

@product_bp.route('/products/read/<int:id>',  methods=['GET'])
@login_required
@hr.require_view_permission.require(http_exception=403)
def products_read(id):
    blockForm = BlockedProductForm()
    unblockForm = UnblockedProductForm()
    offerForm = OfferForm()

    product = db.get_or_404(Product, id)

    if product.blockedProduct != None and (product.seller_id != current_user.id and current_user.role.name == 'wanner'):
        return abort(404)
    return render_template("products/product_read.html", product=product, blockForm=blockForm, unblockForm=unblockForm, offerForm=offerForm)

@product_bp.route('/products/list', methods=['GET'])
@login_required
@hr.require_view_permission.require(http_exception=403)
def products_list():
    search = request.args.get("search")
    page = request.args.get('page', 1, type=int)
    per_page = 10
    query = db.select(Product).where(~Product.offers.any(Offer.accepted_offer.has()))

    if search:
        query=query.where(or_(Product.title.ilike(f"%{search}%"), Product.description.ilike(f"%{search}%")))

    query=query.order_by(Product.title)
    pagination=db.paginate(query, page=page,per_page=per_page, error_out=False)
    return render_template('products/product_list.html', products=pagination.items, pagination=pagination)

@product_bp.route('/products/category/<int:categoryId>', methods=['GET'])
@login_required
@hr.require_view_permission.require(http_exception=403)
def products_by_category(categoryId):
    page = request.args.get('page', 1, type=int)
    per_page = 10

    query = db.select(Product).where(~Product.offers.any(Offer.accepted_offer.has()),Product.category_id == categoryId)
    
    query=query.order_by(Product.title)
    pagination=db.paginate(query, page=page,per_page=per_page, error_out=False)
    return render_template('products/product_list.html', products=pagination.items, pagination=pagination)

@product_bp.route('/products/user/<int:id>')
@login_required
@hr.require_view_permission.require(http_exception=403)
def products_by_user(id):
    page = request.args.get('page', 1, type=int)
    per_page = 10

    query = db.select(Product).where(~Product.offers.any(Offer.accepted_offer.has()), Product.seller_id==id)
        
    query=query.order_by(Product.title)
    pagination=db.paginate(query, page=page,per_page=per_page, error_out=False)
    return render_template('products/product_list.html', products=pagination.items, pagination=pagination, user_filter=True)

@product_bp.route('/products/create', methods=['GET','POST'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def products_create():
    user_bloqueado=db.session.get(BlockedUser, current_user.id)
    if user_bloqueado:
        flash("ERROR. No puedes crear un producto estando bloqueado", 'error')
        return redirect (url_for('product_bp.products_list'))
    
    categories = db.session.query(Category).order_by(Category.name).all()
    form = ProductForm()
    form.category_id.choices = [(category.id, category.name) for category in categories]

    if request.method != 'GET' and request.method != 'POST':
        abort(404)
    
    if request.method == 'POST':
        if form.validate_on_submit():
            try:
                photo_file=form.photo.data
                file_name=secure_filename(photo_file.filename)

                upload_dir = os.path.join(current_app.root_path, 'static', 'uploads', 'photos')
                os.makedirs(upload_dir, exist_ok=True)
                photo_path = os.path.join(upload_dir, file_name)

                new_product = Product()
                form.populate_obj(new_product)

                new_product.seller_id = current_user.id
                new_product.photo=f"/static/uploads/photos/{file_name}"
                photo_file.save(photo_path)
            
                db.session.add(new_product)
                db.session.commit()

                current_app.logger.info(f"Producto creado: {new_product.title}")
                flash("Producto creado correctamente", "success")
                return redirect(url_for('product_bp.products_list'))
            except Exception as e:
                db.session.rollback()
                current_app.logger.error(f"Error al guardar el producto: {e}")
                flash("Error al crear el producto", "error")
        else:
            flash("Por favor, corrige los errores del formulario.", "error")
    return render_template('products/product_create.html', form=form)

@product_bp.route('/products/update/<int:id>', methods=['GET','POST'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def products_update(id):
    product = db.get_or_404(Product, id)
    categories = db.session.query(Category).order_by(Category.name).all()

    form = ProductUpdateForm(obj=product)
    form.category_id.choices = [(category.id, category.name) for category in categories]

    if(product.seller_id != current_user.id):
        flash("No puedes modificar un producto que no es tuyo", "error")
        return redirect(url_for('product_bp.products_read',id=product.id))

    if(product.is_sold):
        flash("No puedes modificar un producto que ya está vendido", "error")
        return redirect(url_for('product_bp.products_read',id=product.id))

    if request.method != 'GET' and request.method != 'POST':
        abort(404)

    if request.method == 'POST':
        if form.validate_on_submit():
            try:
                product.title = form.title.data
                product.description = form.description.data
                product.status = form.status.data

                #Convertimos el decimal en float en caso de que haya un nuevo valor
                if form.price.data is not None:
                    product.price = float(form.price.data)

                photo_file=form.photo.data
                if photo_file and hasattr(photo_file, 'filename') and photo_file.filename:
                    file_name = secure_filename(photo_file.filename)
                    upload_dir = os.path.join(current_app.root_path, 'static', 'uploads', 'photos')
                    os.makedirs(upload_dir, exist_ok=True)
                    photo_path = os.path.join(upload_dir, file_name)

                    photo_file.save(photo_path)

                    product.photo = f"/static/uploads/photos/{file_name}"
                
                product.updated = datetime.now()
                db.session.commit()

                flash("Producto actualizado correctamente", "success")
                return redirect(url_for('product_bp.products_list'))
            except Exception as e:
                db.session.rollback()
                current_app.logger.error(f"Error al actualizar el producto: {e}")
                flash("Error al actualizar el producto", "error")
        else:
            flash("Por favor, corrige los errores del formulario.", "error")
    return render_template('products/product_update.html', product=product, form=form)

@product_bp.route('/products/delete/<int:id>', methods=['GET','POST'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def products_delete(id):
    product = db.get_or_404(Product, id)
    form = DeleteForm()

    if(product.seller_id != current_user.id):
        flash("No puedes eliminar un producto que no es tuyo", "error")
        return redirect(url_for('product_bp.products_read',id=product.id))

    if(product.is_sold):
        flash("No puedes eliminar un producto vendido", "error")
        return redirect(url_for('product_bp.products_read',id=product.id))

    if(product.offers):
        flash("No puedes eliminar un producto que tiene ofertas", "error")
        return redirect(url_for('product_bp.products_read',id=product.id))
    
    if request.method != 'GET' and request.method != 'POST':
        abort(404)

    if request.method == 'POST':
        if form.validate_on_submit():
            try:
                bloqueado=db.session.get(BlockedProduct, product.id)
                if bloqueado:
                    db.session.delete(bloqueado)

                db.session.delete(product)
                db.session.commit()
                flash("Producto eliminado correctamente", "success")
                return redirect(url_for('product_bp.products_list'))
            except Exception:
                db.session.rollback()
        flash("Error al eliminar el producto", "error")
    return render_template('products/product_delete.html', product=product, form=form)