from flask import Flask
from logging.handlers import RotatingFileHandler
import logging
from flask_debugtoolbar import DebugToolbarExtension
from flask_login import LoginManager
from flask_principal import Principal
from .models import db
from .routes.helper_mail import MailManager

login_manager = LoginManager()
principal_manager = Principal()
mail_manager = MailManager()

def create_app():
    # Crea l'aplicació Flask
    app = Flask(__name__)
    app.config.from_object("config.Config")

    # Initialitza flask_principal per a gestionar els rols
    principal_manager.init_app(app)

    #configuracio login
    login_manager.init_app(app)

    # Inicialitza el gestor de correu
    mail_manager.init_app(app)

    # the toolbar is only enabled in debug mode
    toolbar = DebugToolbarExtension()
    toolbar.init_app(app)
    
    #configuracio sistema de registre de logging
    log_handler = RotatingFileHandler('app.log', maxBytes=10240, backupCount=3)
    log_handler.setFormatter(logging.Formatter(
       '%(asctime)s %(levelname)s: %(message)s '
       '[in %(pathname)s:%(lineno)d]'
    ))
    log_handler.setLevel(logging.DEBUG)
    app.logger.addHandler(log_handler)

    # Nivell de registre des de config.py
    log_level = app.config.get('LOG_LEVEL')
    if log_level not in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']:
        raise ValueError('Nivell de registre no vàlid')
    app.logger.setLevel(getattr(logging, log_level))

    #Inicialització ORM
    db.init_app(app)

    # Inicialització Blueprints
    with app.app_context():
        from .routes import routes_main, routes_users, routes_products, routes_auth, routes_block_users, routes_block_products, routes_profile, routes_admin, routes_sales, routes_purchases
        app.register_blueprint(routes_main.main_bp)
        app.register_blueprint(routes_users.user_bp)
        app.register_blueprint(routes_products.product_bp)
        app.register_blueprint(routes_auth.auth_bp)
        app.register_blueprint(routes_block_users.blocked_user_bp)
        app.register_blueprint(routes_block_products.blocked_product_bp)
        app.register_blueprint(routes_profile.profile_bp)
        app.register_blueprint(routes_admin.admin_bp)
        app.register_blueprint(routes_sales.sales_bp)
        app.register_blueprint(routes_purchases.purchase_bp)
    return app

