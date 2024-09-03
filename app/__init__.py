import os
import binascii
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_mail import Mail
from mongoengine import connect
from app.models import User
from dotenv import load_dotenv
import moviepy.config as mp_config

# Charger les variables d'environnement depuis le fichier .env
load_dotenv()

# Initialiser les extensions Flask
login_manager = LoginManager()
csrf = CSRFProtect()
mail = Mail()

def generate_secret_key():
    return binascii.hexlify(os.urandom(24)).decode()

def create_app():
    app = Flask(__name__)

    # Charger la configuration depuis un fichier de configuration
    app.config.from_object('config.Config')

    # Configurer la clé secrète
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY') or generate_secret_key()

    # Configurer les logs
    configure_logging(app)

    # Initialiser MongoEngine
    connect(host=app.config['MONGO_URI'])

    # Initialiser les extensions avec l'application Flask
    login_manager.init_app(app)
    csrf.init_app(app)  # Initialiser CSRFProtect
    mail.init_app(app)  # Initialiser Flask-Mail
    login_manager.login_view = 'auth.login'

    # Configurer la fonction de chargement de l'utilisateur
    @login_manager.user_loader
    def load_user(user_id):
        return User.objects(pk=user_id).first()

    with app.app_context():
        from . import routes, auth, admin  # Importer les modules nécessaires

        # Créer un utilisateur administrateur par défaut
        create_default_admin()

    # Configurer ImageMagick pour MoviePy
    configure_imagemagick()

    # Enregistrer les blueprints
    from app.routes import routes_bp
    app.register_blueprint(routes_bp)

    from app.auth import auth_bp
    app.register_blueprint(auth_bp)

    from app.admin import admin_bp
    app.register_blueprint(admin_bp)

    return app

def configure_logging(app):
    # Créer un gestionnaire de fichier rotatif pour les logs
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    file_handler = RotatingFileHandler('logs/app.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    
    # Ajouter le gestionnaire de fichier à l'application
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('Application startup')

def configure_imagemagick():
    # Spécifier le chemin vers le binaire d'ImageMagick
    imagemagick_binary_path = r"C:\Program Files\ImageMagick-7.1.1-Q16-HDRI\magick.exe"
    mp_config.change_settings({"IMAGEMAGICK_BINARY": imagemagick_binary_path})

def create_default_admin():
    if User.objects.count() == 0:
        admin_user = User(
            username='lecreateur',
            email='lecreateur@example.com',  # Assurez-vous de fournir une adresse email valide
            is_admin=True
        )
        admin_user.set_password('yvon1234')  # Utilisez la méthode pour hasher le mot de passe
        admin_user.save()
        print("Utilisateur administrateur par défaut créé.")
