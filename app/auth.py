from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
from app.forms import LoginForm, SignupForm
from werkzeug.security import check_password_hash
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            user.last_login = datetime.utcnow()
            db.session.commit()
            login_user(user, remember=form.remember_me.data)
            flash('Connexion réussie.', 'success')
            if user.is_admin:
                return redirect(url_for('admin.admin_dashboard'))
            return redirect(url_for('routes.dashboard'))
        else:
            flash('Nom d\'utilisateur ou mot de passe incorrect.', 'error')
    return render_template('login.html', form=form)

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Compte créé avec succès. Vous pouvez maintenant vous connecter.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('signup.html', title='Créer un compte', form=form)

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    session.clear()
    logout_user()
    flash('Déconnexion réussie.', 'success')
    return redirect(url_for('routes.index'))

@auth_bp.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.is_admin and check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=form.remember_me.data)
            flash('Connexion administrateur réussie.', 'success')
            return redirect(url_for('admin.admin_dashboard'))
        else:
            flash('Nom d\'utilisateur ou mot de passe incorrect pour l\'administrateur.', 'error')
    return render_template('admin_login.html', form=form)
