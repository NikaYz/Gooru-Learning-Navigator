# app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
bcrypt = Bcrypt()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)

    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://user:pass@127.0.0.1:3307/gooru_db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = 'your_super_secret_key'

    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)

    from . import models

    from .auth import auth_bp
    from .routes import api
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(api, url_prefix='/api')

    return app