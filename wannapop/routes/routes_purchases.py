from flask import Blueprint, redirect, url_for, render_template, flash, request, abort, current_app
from flask_login import current_user, login_required

from ..models.product import db, Product
from ..models.blocked_users import BlockedUser
from ..models.offer import Offer
from ..forms.offer_form import OfferForm, DeleteOfferForm

from .helper_role import HelperRole as hr
from .. import mail_manager


# Blueprint
purchase_bp = Blueprint(
    "purchase_bp", __name__, template_folder="templates", static_folder="static"
)

@purchase_bp.route('/purchases/create/<int:product_id>',methods=['POST'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def purchases_create(product_id):
    form = OfferForm()

    if request.method == 'POST':
        if form.validate_on_submit():
            try:
                #QUE NO LE HAYA HECHO YA UNA OFERTA
                hasOffer = db.session.execute(db.select(Offer).where(Offer.buyer_id == current_user.id, Offer.product_id == product_id)).scalar_one_or_none()

                if hasOffer != None:
                    flash("Ya has hecho una oferta para este producto", "error")
                    return redirect(url_for('product_bp.products_read', id=product_id))


                product = db.session.execute(db.select(Product).where(Product.id == product_id)).scalar_one_or_none()

                #QUE EL PRODUCTO NO SEA MIO, NO ESTÉ BLOQUEADO Y NO ESTÉ VENDIDO
                if product == None or product.seller_id == current_user.id or product.blockedProduct != None or product.is_sold:
                    flash("No se puede hacer una oferta a este producto", "error")
                    return redirect(url_for('product_bp.products_read', id=product_id))


                #EL COMPRADOR NO PUEDE ESTAR BLOQUEADO
                comprador_bloqueado = db.session.get(BlockedUser, current_user.id)
                if comprador_bloqueado:
                    flash("No puedes hacer ofertas estando bloqueado", "error")
                    return redirect(url_for('product_bp.products_read', id=product_id))

                #EL VENDEDOR NO PUEDE ESTAR BLOQUEADO
                vendedor_bloqueado = db.session.get(BlockedUser, product.seller_id)
                if vendedor_bloqueado:
                    flash("No puedes ofertar por productos de un usuario bloqueado", "error")
                    return redirect(url_for('product_bp.products_read', id=product_id))

            
                #EL PRECIO DE LA OFERTA ES MAYOR O IGUAL AL DEL PRODUCTO
                if float(form.offer.data) < product.price:
                    current_app.logger.error(f"data: {form.offer.data} precio: {product.price}")
                    flash("La oferta debe ser mayor o igual al precio del producto", "error")
                    return redirect(url_for('product_bp.products_read', id=product_id))

                new_offer = Offer()
                new_offer.product_id = product_id
                new_offer.buyer_id = current_user.id
                new_offer.offer = form.offer.data

                db.session.add(new_offer)
                db.session.commit()

                #enviar correo si producto recibe la oferta
                mail_manager.send_oferta_recibida(product, new_offer)

                flash("Oferta enviada correctamente", "success")
                return redirect(url_for('purchase_bp.purchases_pending'))

            except Exception as e:
                db.session.rollback()
                current_app.logger.error(f"Error al crear la oferta: {e}")
                flash("Error al crear la oferta", "error")
        else:
            flash("Por favor, corrige los errores del formulario.", "error")
    return redirect(url_for('product_bp.products_read',id=product_id))

@purchase_bp.route('/purchases/pending',methods=['GET'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def purchases_pending():
    form=OfferForm()
    delete_form=DeleteOfferForm()
    purchases = db.session.execute(db.select(Offer).filter(Offer.buyer_id == current_user.id, Offer.active == 1, Offer.accepted_offer == None).order_by(Offer.created)).scalars().all()
    
    return render_template('purchases/purchases_pending.html', purchases=purchases, form=form, delete_form=delete_form)

@purchase_bp.route('/purchases/accepted',methods=['GET'])
@login_required
def purchases_accepted():
    purchases = db.session.execute(db.select(Offer).filter(Offer.buyer_id == current_user.id, Offer.active == 1, Offer.accepted_offer != None).order_by(Offer.created)).scalars().all()

    return render_template('purchases/purchases_accepted.html', purchases=purchases)

@purchase_bp.route('/purchases/update/<int:offer_id>',methods=['POST'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def purchases_update(offer_id):
    offer_to_update = db.get_or_404(Offer, offer_id)
    if offer_to_update.buyer_id != current_user.id:       
        abort(403)

    form = OfferForm()

    if request.method == 'POST':
        if form.validate_on_submit():
            

            if float(form.offer.data) < offer_to_update.product.price:
                flash("La oferta debe ser mayor o igual al precio del producto", "error")
    
            elif offer_to_update != None and offer_to_update.active == 1 and offer_to_update.accepted_offer == None:
                try:
                    offer_to_update.offer = form.offer.data
                    db.session.commit()
                    mail_manager.send_oferta_actualizada(offer_to_update)

                    flash("Oferta actualizada correctamente", "success")
                    return redirect(url_for('purchase_bp.purchases_pending'))

                except Exception as e:
                    db.session.rollback()
                    current_app.logger.error(f"Error al actualizar la oferta: {e}")
                    flash("Error al actualizar la oferta", "error")
            else:
                flash("Esta oferta no se puede actualizar", "error")            
        else:
            flash("Por favor, corrige los errores del formulario.", "error")
    return redirect(url_for('purchase_bp.purchases_pending'))

@purchase_bp.route('/purchases/delete/<int:offer_id>',methods=['POST'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def purchases_delete(offer_id):
    form = DeleteOfferForm()

    if request.method == 'POST':
        if form.validate_on_submit():
            try:
                offer_to_delete = db.session.get(Offer, offer_id)

                if offer_to_delete.buyer_id == current_user.id and offer_to_delete.active == 1 and offer_to_delete.accepted_offer == None:
                    db.session.delete(offer_to_delete)
                    db.session.commit()
                    flash("Oferta eliminada correctamente", "success")
                else:
                    flash("No puedes eliminar esta oferta", "error")
            except Exception:
                db.session.rollback()
        else:
            flash("Error al eliminar la oferta", "error")
    return redirect(url_for('purchase_bp.purchases_pending'))

@purchase_bp.route('/purchases/inactive',methods=['GET'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def purchases_inactive():
    offers = db.session.execute(db.select(Offer).where(Offer.buyer_id == current_user.id, Offer.active == 0)).scalars().all()
    print("OFERTAS INACTIVAS:", offers)
    return render_template('purchases/purchases_inactive.html', offers=offers )