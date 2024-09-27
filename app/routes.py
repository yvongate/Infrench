from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from app.process_without_api import process_without_api
from app.forms import ProcessWithoutApiForm
from app.models import Video, User  # Importez les modèles mongoengine
import logging
from app.forms import ForgotPasswordForm

routes_bp = Blueprint('routes', __name__)

# Configure logging
logging.basicConfig(
    filename='app.log',
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def add_suffix_to_filename(filename, suffix):
    name, ext = os.path.splitext(filename)
    return f"{name}_{suffix}{ext}"

@routes_bp.route('/')
def index():
    logger.debug("Accès à la page d'accueil.")
    return render_template('index.html')

@routes_bp.route('/how_to_use_and_improve_english')
def how_to_use_and_improve_english():
    logger.debug("Accès à la page 'How to Use and Improve English'.")
    return render_template('how_to_use_and_improve_english.html')

@routes_bp.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    logger.debug(f"Accès au tableau de bord par l'utilisateur : {current_user.username}")
    
    videos = Video.objects(user_id=current_user.id)
    process_without_api_form = ProcessWithoutApiForm()

    if process_without_api_form.validate_on_submit():
        video_file = process_without_api_form.video.data
        if video_file and allowed_file(video_file.filename):
            original_filename = secure_filename(video_file.filename)
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], original_filename)
            video_file.save(save_path)
            logger.info(f"Fichier téléchargé sans API : {original_filename}")

            try:
                output_filename = add_suffix_to_filename(original_filename, "traduction")
                output_path = os.path.join(current_app.config['UPLOAD_FOLDER'], output_filename)
                process_without_api(save_path, output_path)
                logger.info(f"Vidéo traitée et réencodée avec succès : {output_filename}")

                # Supprimer la vidéo originale
                os.remove(save_path)
                
                flash('Vidéo traitée et réencodée avec succès!', 'success')
                Video(user_id=current_user.id, original_filename=original_filename, filename=output_filename).save()
            except Exception as e:
                logger.error(f"Erreur lors du traitement sans API : {str(e)}")
                flash(str(e), 'error')
                return redirect(url_for('routes.dashboard'))

    return render_template('dashboard.html', 
                           title='Dashboard', 
                           username=current_user.username, 
                           videos=videos, 
                           process_without_api_form=process_without_api_form)

@routes_bp.route('/process_without_api', methods=['POST'])
@login_required
def process_without_api_route():
    form = ProcessWithoutApiForm()
    if form.validate_on_submit():
        video_file = form.video.data
        if video_file and allowed_file(video_file.filename):
            original_filename = secure_filename(video_file.filename)
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], original_filename)
            video_file.save(save_path)
            logger.info(f"Fichier téléchargé pour traitement sans API : {original_filename}")

            try:
                output_filename = add_suffix_to_filename(original_filename, "traduction")
                output_path = os.path.join(current_app.config['UPLOAD_FOLDER'], output_filename)
                process_without_api(save_path, output_path)
                logger.info(f"Vidéo traitée et réencodée avec succès : {output_filename}")

                # Supprimer la vidéo originale
                os.remove(save_path)

                flash('Vidéo traitée et réencodée avec succès!', 'success')
                Video(user_id=current_user.id, original_filename=original_filename, filename=output_filename).save()
            except Exception as e:
                logger.error(f"Erreur lors du traitement sans API : {str(e)}")
                flash(str(e), 'error')
    return redirect(url_for('routes.dashboard'))

@routes_bp.route('/uploads/<path:filename>')
def serve_uploaded_file(filename):
    logger.info(f"Demande de téléchargement pour le fichier : {filename}")
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@routes_bp.route('/delete_video/<video_id>', methods=['POST'])
@login_required
def delete_video(video_id):
    logger.debug(f"Tentative de suppression de la vidéo avec id: {video_id}")
    
    video = Video.objects(id=video_id).first()
    if not video:
        logger.debug(f"Vidéo non trouvée pour l'id: {video_id}")
        flash('Vidéo non trouvée.', 'error')
        return redirect(url_for('routes.dashboard'))
    
    try:
        video_path = os.path.join(current_app.config['UPLOAD_FOLDER'], video.filename)
        if os.path.exists(video_path):
            os.remove(video_path)
            logger.debug(f"Fichier vidéo supprimé: {video_path}")
        
        video.delete()
        logger.debug(f"Entrée vidéo supprimée de la base de données: {video_id}")
        flash('Vidéo supprimée avec succès.', 'success')
    except Exception as e:
        logger.error(f"Erreur lors de la suppression de la vidéo: {str(e)}")
        flash(str(e), 'error')
    
    return redirect(url_for('routes.dashboard'))

@routes_bp.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    form = ForgotPasswordForm()  # Créez une instance du formulaire

    if form.validate_on_submit():  # Si le formulaire est validé
        email = form.email.data  # Obtenez l'adresse email du formulaire

        # Logique pour traiter l'email et envoyer un lien de réinitialisation du mot de passe
        flash('Un lien de réinitialisation a été envoyé à votre adresse e-mail.', 'success')
        return redirect(url_for('routes.index'))  # Redirigez vers la page d'accueil ou une autre page

    # Si la méthode est GET ou si la validation échoue, affichez la page de réinitialisation du mot de passe
    return render_template('forgot_password.html', form=form)



@routes_bp.route('/admin/stats')
@login_required
def admin_stats():
    logger.debug("Accès aux statistiques administratives.")
    
    user_count = User.objects(is_admin=False).count()
    admin_count = User.objects(is_admin=True).count()
    video_count = Video.objects.count()
    
    logger.info(f"Statistiques: {user_count} utilisateurs, {admin_count} admins, {video_count} vidéos.")
    return render_template('admin_stats.html', user_count=user_count, admin_count=admin_count, video_count=video_count)

# Inclure les routes admin depuis admin.py
from app.admin import admin_bp
routes_bp.register_blueprint(admin_bp, url_prefix='/admin')
