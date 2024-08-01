from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from app.process_with_api import process_with_api
from app.process_without_api import process_without_api
from app.forms import ProcessWithApiForm, ProcessWithoutApiForm
from app.models import Video, User
from app import db

routes_bp = Blueprint('routes', __name__)

def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def add_suffix_to_filename(filename, suffix):
    name, ext = os.path.splitext(filename)
    return f"{name}_{suffix}{ext}"

@routes_bp.route('/')
def index():
    return render_template('index.html')

@routes_bp.route('/how_to_use_and_improve_english')
def how_to_use_and_improve_english():
    return render_template('how_to_use_and_improve_english.html')



@routes_bp.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    videos = Video.query.filter_by(user_id=current_user.id).all()
    process_with_api_form = ProcessWithApiForm()
    process_without_api_form = ProcessWithoutApiForm()

    if process_with_api_form.validate_on_submit():
        video_file = process_with_api_form.video.data
        api_key = process_with_api_form.api_key.data
        if video_file and api_key:
            original_filename = secure_filename(video_file.filename)
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], original_filename)
            video_file.save(save_path)

            try:
                output_filename = add_suffix_to_filename(original_filename, "traduction")
                output_path = os.path.join(current_app.config['UPLOAD_FOLDER'], output_filename)
                process_with_api(save_path, output_path, api_key)
                flash("Vidéo traitée avec succès avec l'API!", 'success')
                new_video = Video(user_id=current_user.id, original_filename=original_filename, filename=output_filename)
                db.session.add(new_video)
                db.session.commit()
            except Exception as e:
                flash(str(e), 'error')
                return redirect(url_for('routes.dashboard'))
    
    if process_without_api_form.validate_on_submit():
        video_file = process_without_api_form.video.data
        if video_file and allowed_file(video_file.filename):
            original_filename = secure_filename(video_file.filename)
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], original_filename)
            video_file.save(save_path)

            try:
                output_filename = add_suffix_to_filename(original_filename, "traduction")
                output_path = os.path.join(current_app.config['UPLOAD_FOLDER'], output_filename)
                process_without_api(save_path, output_path)
                flash('Vidéo traitée sans API avec succès!', 'success')
                new_video = Video(user_id=current_user.id, original_filename=original_filename, filename=output_filename)
                db.session.add(new_video)
                db.session.commit()
            except Exception as e:
                flash(str(e), 'error')
                return redirect(url_for('routes.dashboard'))

    return render_template('dashboard.html', 
                           title='Dashboard', 
                           username=current_user.username, 
                           videos=videos, 
                           process_with_api_form=process_with_api_form,
                           process_without_api_form=process_without_api_form)

@routes_bp.route('/process_with_api', methods=['POST'])
@login_required
def process_with_api_route():
    form = ProcessWithApiForm()
    if form.validate_on_submit():
        video_file = form.video.data
        api_key = form.api_key.data
        if video_file and api_key:
            original_filename = secure_filename(video_file.filename)
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], original_filename)
            video_file.save(save_path)

            try:
                output_filename = add_suffix_to_filename(original_filename, "traduction")
                output_path = os.path.join(current_app.config['UPLOAD_FOLDER'], output_filename)
                process_with_api(save_path, output_path, api_key)
                flash("Vidéo traitée avec succès avec l'API!", 'success')
                new_video = Video(user_id=current_user.id, original_filename=original_filename, filename=output_filename)
                db.session.add(new_video)
                db.session.commit()
            except Exception as e:
                flash(str(e), 'error')
    return redirect(url_for('routes.dashboard'))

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

            try:
                output_filename = add_suffix_to_filename(original_filename, "traduction")
                output_path = os.path.join(current_app.config['UPLOAD_FOLDER'], output_filename)
                process_without_api(save_path, output_path)
                flash('Vidéo traitée sans API avec succès!', 'success')
                new_video = Video(user_id=current_user.id, original_filename=original_filename, filename=output_filename)
                db.session.add(new_video)
                db.session.commit()
            except Exception as e:
                flash(str(e), 'error')
    return redirect(url_for('routes.dashboard'))

@routes_bp.route('/uploads/<path:filename>')
def serve_uploaded_file(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@routes_bp.route('/delete_video/<int:video_id>', methods=['POST'])
@login_required
def delete_video(video_id):
    video = Video.query.get_or_404(video_id)
    if video.user_id != current_user.id:
        flash('Vous n\'avez pas la permission de supprimer cette vidéo.', 'error')
        return redirect(url_for('routes.dashboard'))
    
    try:
        video_path = os.path.join(current_app.config['UPLOAD_FOLDER'], video.filename)
        if os.path.exists(video_path):
            os.remove(video_path)
        
        db.session.delete(video)
        db.session.commit()
        flash('Vidéo supprimée avec succès.', 'success')
    except Exception as e:
        flash(str(e), 'error')
    
    return redirect(url_for('routes.dashboard'))

@routes_bp.route('/admin/stats')
@login_required
def admin_stats():
    user_count = User.query.filter_by(is_admin=False).count()
    admin_count = User.query.filter_by(is_admin=True).count()
    video_count = Video.query.count()
    
    return render_template('admin_stats.html', user_count=user_count, admin_count=admin_count, video_count=video_count)

# Include admin routes from admin.py
from app.admin import admin_bp
routes_bp.register_blueprint(admin_bp, url_prefix='/admin')
