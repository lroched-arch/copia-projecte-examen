from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .user import User
from .product import Product
from .role import Role
from .category import Category
from .blocked_users import BlockedUser
from .blocked_product import BlockedProduct
