from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from mongoengine.queryset.visitor import Q
from app.models import User, Activity, Video
from app.forms import UserForm, SearchForm
from datetime import datetime
from bson import ObjectId
from bson.errors import InvalidId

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
    user_count = User.objects.count()
    admin_count = User.objects(is_admin=True).count()
    video_count = Video.objects.count()
    
    return render_template('admin/admin_dashboard.html', user_count=user_count, admin_count=admin_count, video_count=video_count)

# User list route with search and filter
@admin_bp.route('/users', methods=['GET', 'POST'])
@login_required
def user_list():
    form = SearchForm()
    query = User.objects

    if form.validate_on_submit():
        search_term = form.search_term.data
        filter_by = form.filter_by.data
        if search_term:
            if filter_by == 'username':
                query = query.filter(Q(username__icontains=search_term))
            elif filter_by == 'email':
                query = query.filter(Q(email__icontains=search_term))
            elif filter_by == 'role':
                query = query.filter(Q(is_admin=(search_term.lower() == 'admin')))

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
        user.save()
        flash('Utilisateur créé avec succès.', 'success')
        return redirect(url_for('admin.user_list'))
    return render_template('admin/user_form.html', form=form, title='Créer un utilisateur')

# Edit user route
@admin_bp.route('/users/<string:user_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    try:
        user = User.objects.get(id=ObjectId(user_id))
    except User.DoesNotExist:
        flash('Utilisateur non trouvé.', 'error')
        return redirect(url_for('admin.user_list'))

    form = UserForm(obj=user)
    if form.validate_on_submit():
        form.populate_obj(user)
        user.save()
        flash('Utilisateur mis à jour avec succès.', 'success')
        return redirect(url_for('admin.user_list'))
    return render_template('admin/edit_user.html', form=form, user=user)


# Delete user route
@admin_bp.route('/users/<string:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    try:
        user = User.objects.get(id=ObjectId(user_id))
        user.delete()
        flash('Utilisateur supprimé avec succès.', 'success')
    except (User.DoesNotExist, InvalidId):
        flash("L'utilisateur n'existe pas.", 'danger')
    return redirect(url_for('admin.user_list'))

# Stats route
@admin_bp.route('/stats')
@login_required
def stats():
    user_count = User.objects.count()
    admin_count = User.objects(is_admin=True).count()
    video_count = Video.objects.count()
    
    # Activity statistics
    activities = Activity.objects.aggregate([
        {"$group": {"_id": "$user_id", "activity_count": {"$sum": 1}}},
        {"$lookup": {"from": "user", "localField": "_id", "foreignField": "_id", "as": "user"}},
        {"$unwind": "$user"},
        {"$project": {"username": "$user.username", "activity_count": 1}}
    ])
    
    return render_template('admin/stats.html', user_count=user_count, admin_count=admin_count, video_count=video_count, activities=activities)

# Reports route
@admin_bp.route('/reports')
@login_required
def reports():
    user_activities = Activity.objects.aggregate([
        {"$group": {"_id": "$user_id", "count": {"$sum": 1}}},
        {"$lookup": {"from": "user", "localField": "_id", "foreignField": "_id", "as": "user"}},
        {"$unwind": "$user"},
        {"$project": {"username": "$user.username", "activity_count": "$count"}}
    ])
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
            search_results = User.objects(username__icontains=search_query)
        elif search_by == 'email':
            search_results = User.objects(email__icontains=search_query)

    return render_template('admin/search_users.html', search_results=search_results)
