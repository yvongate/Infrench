import os
from app import create_app
from flask import send_from_directory

def create_and_configure_app():
    # Créer l'application Flask
    app = create_app()

    # Assurez-vous que le dossier pour les téléchargements existe
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Route pour servir les fichiers du dossier uploads
    @app.route('/uploads/<path:filename>')
    def serve_uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    return app

if __name__ == '__main__':
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
    
    try:
        app = create_and_configure_app()
        # Modifier cette ligne pour écouter sur toutes les interfaces réseau
        app.run(host='0.0.0.0', port=5000, debug=True)
    except Exception as e:
        print(f"Une erreur est survenue lors du démarrage de l'application : {e}")

#un compte admin par defaut
#username: yvontab
#password: 1234

