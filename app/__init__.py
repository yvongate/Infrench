from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
import os
import binascii

# Initialiser les extensions Flask
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()

def generate_secret_key():
    return binascii.hexlify(os.urandom(24)).decode()

def create_app():
    app = Flask(__name__)

    # Charger la configuration depuis un fichier de configuration
    app.config.from_object('config.Config')

    # Configurer la clé secrète et l'URI de la base de données
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', generate_secret_key())
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///your_database.db')
    app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'uploads')

    # Initialiser les extensions avec l'application Flask
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)  # Initialiser CSRFProtect
    login_manager.login_view = 'auth.login'

    with app.app_context():
        from . import routes, models, auth  # Importer les modules nécessaires
        db.create_all()

        # Importer le modèle User
        from app.models import User

        # Créer un utilisateur admin par défaut s'il n'existe pas
        if not User.query.filter_by(username='lecreateur').first():
            admin_user = User(username='lecreateur', email='lecreateur@example.com', is_admin=True)
            admin_user.set_password('yvonlemeileuradmin1234')
            db.session.add(admin_user)
            db.session.commit()

    # Enregistrer les blueprints
    from app.routes import routes_bp
    app.register_blueprint(routes_bp)

    from app.auth import auth_bp
    app.register_blueprint(auth_bp)

    from app.admin import admin_bp
    app.register_blueprint(admin_bp)

    return app

# Importer les modèles pour s'assurer qu'ils sont correctement initialisés
from app import models
