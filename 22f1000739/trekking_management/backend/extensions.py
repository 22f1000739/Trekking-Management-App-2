from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

# These are created here (not inside app.py) so that models.py and
# routes files can import "db" without causing a circular import
# with app.py.
db = SQLAlchemy()
jwt = JWTManager()
