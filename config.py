from os import environ, path
from dotenv import load_dotenv

basedir = path.abspath(path.dirname(__file__))
load_dotenv(path.join(basedir, '.env'))

class Config:
    # General Config
    ENVIRONMENT = environ.get("ENVIRONMENT")
    FLASK_APP = environ.get("FLASK_APP")
    FLASK_DEBUG = environ.get("FLASK_DEBUG")
    SECRET_KEY = environ.get("SECRET_KEY")

    LOG_LEVEL=environ.get('LOG_LEVEL', 'DEBUG').upper()
    
    # Base de dades: si no hi és al .env, fa servir SQLite
    default_db_uri = "sqlite:///" + basedir + "/sqlite/database.db"
    SQLALCHEMY_DATABASE_URI = environ.get("SQLALCHEMY_DATABASE_URI", default_db_uri)
    SQLALCHEMY_ECHO = environ.get("SQLALCHEMY_ECHO") == "True"
    
    # Debug toolbar
    DEBUG_TB_ENABLED = environ.get("DEBUG_TB_ENABLED") == "True"
    DEBUG_TB_INTERCEPT_REDIRECTS = environ.get('DEBUG_TB_INTERCEPT_REDIRECTS', 'False').lower() == 'true'

    # Correu
    # clau secreta per a les sessions guardades a les cookies
    SECRET_KEY = environ.get('SECRET_KEY')
    MAIL_SENDER_NAME = environ.get('MAIL_SENDER_NAME')
    MAIL_SENDER_ADDR = environ.get('MAIL_SENDER_ADDR')
    MAIL_SENDER_PASSWORD = environ.get('MAIL_SENDER_PASSWORD')
    MAIL_SMTP_SERVER = environ.get('MAIL_SMTP_SERVER')
    MAIL_SMTP_PORT = int(environ.get('MAIL_SMTP_PORT'))
    MAIL_STARTTLS = environ.get('MAIL_STARTTLS') == "True"
    MAIL_AUTH = environ.get('MAIL_AUTH') == "True"

    CONTACT_ADDR = environ.get('CONTACT_ADDR')
    
