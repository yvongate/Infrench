import os
from dotenv import load_dotenv

# Charger les variables d'environnement depuis le fichier .env
load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY') or 'your-secret-key'
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb+srv://kouahoyvonmail:GTCIk3gdqJ47JMR6@cluster0.svtl0sk.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0')
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True').lower() in ['true', 'on', '1']
    MAIL_USE_SSL = os.getenv('MAIL_USE_SSL', 'False').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.getenv('MAIL_USERNAME', 'Kouahoyvonmail@gmail.com')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD', 'lauj snva joei htzt')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER', 'Kouahoyvonmail@gmail.com')
