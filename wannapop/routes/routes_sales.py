from flask import Blueprint, redirect, url_for, render_template, flash, request, abort, current_app
from flask_login import current_user, login_required
from ..models.offer import Offer
from ..models.product import Product
from ..models import db
from ..forms.user_form import ProfileUpdate
from .helper_role import HelperRole as hr
from ..forms.accept_offer_form import AcceptOfferForm,DeleteAcceptForm
from ..models.accepted_offer import AcceptedOffer
from .. import mail_manager


from .helper_role import HelperRole as hr

sales_bp = Blueprint(
    "sales_bp", __name__, template_folder="templates", static_folder="static"
)

@sales_bp.route('/sales/pending', methods=['GET'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def sales_pending():
    offers = db.session.execute(db.select(Offer).join(Offer.product).where(Product.seller_id == current_user.id, Offer.active == 1, Offer.accepted_offer == None).order_by(Offer.product_id, Offer.offer.desc())).scalars().all()
    #dame las ofertas, uniéndolas con su producto, donde el vendedor del producto soy yo, la oferta está activa y no tiene aceptación; ordenadas por producto y, dentro de cada producto, de la oferta más alta a la más baja
    form=AcceptOfferForm()
        
    return render_template('sales/sales_pending.html', offers=offers, form=form)

 
@sales_bp.route('/sales/accepted', methods=['GET'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def sales_accepted():
    offers=db.session.execute(db.select(Offer).join(Offer.product).where(Product.seller_id == current_user.id, Offer.accepted_offer != None)).scalars().all()
    form=AcceptOfferForm()
    delete_form=DeleteAcceptForm()
    return render_template('sales/sales_accepted.html', offers=offers, form=form, delete_form=delete_form)


@sales_bp.route('/sales/accept/<int:offer_id>', methods=['POST'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def sales_accept(offer_id):
    offer = db.get_or_404(Offer, offer_id)
    
    if offer.product.seller_id!=current_user.id:
        abort(403)
    
    if offer.product.is_sold:
        flash("Este producto ya está vendido", "error")
        return redirect(url_for('sales_bp.sales_pending'))
    
    if request.method == 'POST':
        form=AcceptOfferForm()
        
        if form.validate_on_submit():
            try:
                offer_accept = AcceptedOffer()
                offer_accept.offer_id=offer_id
                form.populate_obj(offer_accept)
                
                for otra in offer.product.offers:      # son solo las ofertas de mi producto
                    if otra.id != offer.id:
                        otra.active = 0
                
                
                db.session.add(offer_accept)
                db.session.commit()
                mail_manager.send_oferta_aceptada(offer)
                for otra in offer.product.offers:
                    if otra.id != offer.id:
                        mail_manager.send_producto_vendido(otra)
                
                current_app.logger.info(f"Oferta aceptada: {offer_accept}")
                flash("Venta aceptada", "success")
                return redirect(url_for('sales_bp.sales_accepted'))
            
            except Exception as e:
                db.session.rollback()
                current_app.logger.error(f"Error al aceptar la oferta: {e}")
                flash("Error al aceptar la oferta", "error")
    
        else:
            flash("Las instrucciones son obligatorias", "error")
                  
    return redirect(url_for('sales_bp.sales_pending'))

@sales_bp.route('/sales/update/<int:accepted_offer_id>', methods=['POST'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def sales_update(accepted_offer_id):
    accepted = db.get_or_404(AcceptedOffer, accepted_offer_id)
    
    if accepted.offer.product.seller_id!=current_user.id:
        abort(403)
        
    form=AcceptOfferForm()
    
    if form.validate_on_submit():
        try:
            accepted.instructions=form.instructions.data
            
            db.session.commit()
            
            current_app.logger.info(f"Instrucciones actualizadas de la oferta: {accepted}")
            flash("Instrucciones actualizadas", "success")
            return redirect(url_for('sales_bp.sales_accepted'))
        
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error al actualizar las instrucciones: {e}")
            flash("Error al actualizar las instrucciones", "error")

    else:
        flash("Las instrucciones son obligatorias", "error")
                
    return redirect(url_for('sales_bp.sales_accepted'))

@sales_bp.route('/sales/delete/<int:accepted_offer_id>', methods=['POST'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def sales_delete(accepted_offer_id):
    offer_accepted=db.get_or_404(AcceptedOffer, accepted_offer_id)
    
    if offer_accepted.offer.product.seller_id!=current_user.id:
        abort(403)
        
    delete_form=DeleteAcceptForm()
    
    if delete_form.validate_on_submit():
        try:
            offer = offer_accepted.offer
            for o in offer_accepted.offer.product.offers:
                if o.active==0:
                    o.active=1
            
            db.session.delete(offer_accepted)
            db.session.commit()
            mail_manager.send_oferta_cancelada(offer)
            flash("Se ha deshecho la aceptación de oferta", "success")
            return redirect(url_for('sales_bp.sales_pending'))
            
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error al deshacer la aceptación de oferta: {e}")
            flash("Error al deshacer la aceptación de oferta", "error")
            return redirect(url_for('sales_bp.sales_accepted'))
        
    return redirect(url_for('sales_bp.sales_accepted'))

@sales_bp.route('/sales/inactive', methods=['GET'])
@login_required
@hr.require_wanner_role.require(http_exception=403)
def sales_inactive():
    offers = db.session.execute(db.select(Offer).join(Offer.product).where(Product.seller_id == current_user.id, Offer.active == 0).order_by(Offer.product_id, Offer.offer.desc())).scalars().all()
    return render_template('sales/sales_inactive.html', offers=offers)

