from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import User, Activity, Video
from app.forms import UserForm, SearchForm
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Restrict access to admin routes to admin users only
@admin_bp.before_request
def restrict_to_admin():
    if not current_user.is_authenticated or not current_user.is_admin:
        flash('Accès réservé aux administrateurs.', 'danger')
        return redirect(url_for('auth.login'))

# Admin dashboard route
@admin_bp.route('/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Accès réservé aux administrateurs.', 'danger')
        return redirect(url_for('auth.login'))

    # Statistics
    user_count = User.query.count()
    admin_count = User.query.filter_by(is_admin=True).count()
    video_count = Video.query.count()
    
    return render_template('admin/admin_dashboard.html', user_count=user_count, admin_count=admin_count, video_count=video_count)

# User list route with search and filter
@admin_bp.route('/users', methods=['GET', 'POST'])
@login_required
def user_list():
    form = SearchForm()
    query = User.query

    if form.validate_on_submit():
        search_term = form.search_term.data
        filter_by = form.filter_by.data
        if search_term:
            if filter_by == 'username':
                query = query.filter(User.username.ilike(f'%{search_term}%'))
            elif filter_by == 'email':
                query = query.filter(User.email.ilike(f'%{search_term}%'))
            elif filter_by == 'role':
                query = query.filter(User.is_admin == (search_term.lower() == 'admin'))

    users = query.all()
    return render_template('admin/user_list.html', users=users, form=form)

# Create user route
@admin_bp.route('/users/create', methods=['GET', 'POST'])
@login_required
def create_user():
    form = UserForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, is_admin=form.is_admin.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Utilisateur créé avec succès.', 'success')
        return redirect(url_for('admin.user_list'))
    return render_template('admin/user_form.html', form=form, title='Créer un utilisateur')

# Edit user route
@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserForm(obj=user)
    if form.validate_on_submit():
        user.username = form.username.data
        user.email = form.email.data
        user.is_admin = form.is_admin.data
        if form.password.data:
            user.set_password(form.password.data)
        db.session.commit()
        flash('Utilisateur modifié avec succès.', 'success')
        return redirect(url_for('admin.user_list'))
    return render_template('admin/user_form.html', form=form, user=user, title='Modifier l\'utilisateur')

# Delete user route
@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('Utilisateur supprimé avec succès.', 'success')
    return redirect(url_for('admin.user_list'))

# Stats route
@admin_bp.route('/stats')
@login_required
def stats():
    user_count = User.query.count()
    admin_count = User.query.filter_by(is_admin=True).count()
    video_count = Video.query.count()
    
    # Activity statistics
    activities = db.session.query(
        User.username,
        func.count(Activity.id).label('activity_count')
    ).join(Activity).group_by(User.username).all()
    
    return render_template('admin/stats.html', user_count=user_count, admin_count=admin_count, video_count=video_count, activities=activities)

# Reports route
@admin_bp.route('/reports')
@login_required
def reports():
    user_activities = db.session.query(User.username, func.count(Activity.id)).join(Activity).group_by(User.username).all()
    return render_template('admin/reports.html', user_activities=user_activities)

@admin_bp.route('/search_users', methods=['GET'])
@login_required
def search_users():
    if not current_user.is_admin:
        flash('Accès non autorisé.', 'error')
        return redirect(url_for('routes.dashboard'))

    search_query = request.args.get('search_term', '')
    search_by = request.args.get('search_by', '')
    search_results = []

    if search_query:
        if search_by == 'username':
            search_results = User.query.filter(User.username.like(f'%{search_query}%')).all()
        elif search_by == 'email':
            search_results = User.query.filter(User.email.like(f'%{search_query}%')).all()

    return render_template('admin/search_users.html', search_results=search_results)



