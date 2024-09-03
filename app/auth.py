from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from app.models import User
from app.forms import LoginForm, SignupForm, ForgotPasswordForm, ResetPasswordForm
from flask_mail import Message
from itsdangerous import URLSafeTimedSerializer, BadTimeSignature, SignatureExpired
from app import mail

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.objects(email=form.email.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            user.last_login = datetime.utcnow()
            user.save()
            login_user(user, remember=form.remember_me.data)
            flash('Connexion réussie.', 'success')
            if user.is_admin:
                return redirect(url_for('admin.admin_dashboard'))
            return redirect(url_for('routes.dashboard'))
        else:
            flash('Email ou mot de passe incorrect.', 'error')
    return render_template('login.html', form=form)

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        existing_user = User.objects(email=form.email.data).first()
        if existing_user is None:
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            user.is_verified = False
            user.save()
            send_verification_email(user)
            flash('Un email de vérification a été envoyé à votre adresse email.', 'info')
            return redirect(url_for('auth.login'))
        else:
            flash('Cet email est déjà utilisé. Veuillez en choisir un autre.', 'error')
    return render_template('signup.html', title='Créer un compte', signup_form=form)

def send_verification_email(user):
    token = generate_verification_token(user.email)
    msg = Message('Vérifiez votre adresse email', sender='noreply@demo.com', recipients=[user.email])
    link = url_for('auth.verify_email', token=token, _external=True)
    msg.body = f'Pour vérifier votre adresse email, cliquez sur le lien suivant: {link}'
    mail.send(msg)

def generate_verification_token(email):
    serializer = URLSafeTimedSerializer('your_secret_key')
    return serializer.dumps(email, salt='email-verification-salt')

@auth_bp.route('/verify_email/<token>', methods=['GET'])
def verify_email(token):
    try:
        email = confirm_verification_token(token)
    except (BadTimeSignature, SignatureExpired):
        flash('Le lien de vérification est invalide ou a expiré.', 'danger')
        return redirect(url_for('auth.signup'))

    user = User.objects(email=email).first()
    if user:
        user.is_verified = True
        user.save()
        flash('Votre adresse email a été vérifiée avec succès.', 'success')
    else:
        flash('Utilisateur introuvable.', 'danger')
    return redirect(url_for('auth.login'))

def confirm_verification_token(token, expiration=3600):
    serializer = URLSafeTimedSerializer('your_secret_key')
    try:
        email = serializer.loads(token, salt='email-verification-salt', max_age=expiration)
    except (BadTimeSignature, SignatureExpired):
        return False
    return email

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
        user = User.objects(email=form.email.data).first()
        if user and user.is_admin and check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=form.remember_me.data)
            flash('Connexion administrateur réussie.', 'success')
            return redirect(url_for('admin.admin_dashboard'))
        else:
            flash('Email ou mot de passe incorrect pour l\'administrateur.', 'error')
    return render_template('admin_login.html', form=form)

@auth_bp.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        email = form.email.data
        send_reset_email(email)
        flash('Un lien de réinitialisation de mot de passe a été envoyé à votre email.', 'info')
        return redirect(url_for('auth.login'))
    return render_template('forgot_password.html', form=form)

def send_reset_email(email):
    token = generate_reset_token(email)
    msg = Message('Réinitialisation de votre mot de passe', sender='noreply@demo.com', recipients=[email])
    link = url_for('auth.reset_password', token=token, _external=True)
    msg.body = f'Pour réinitialiser votre mot de passe, cliquez sur le lien suivant: {link}'
    mail.send(msg)

def generate_reset_token(email):
    serializer = URLSafeTimedSerializer('your_secret_key')
    return serializer.dumps(email, salt='password-reset-salt')

def confirm_reset_token(token, expiration=3600):
    serializer = URLSafeTimedSerializer('your_secret_key')
    try:
        email = serializer.loads(token, salt='password-reset-salt', max_age=expiration)
    except (BadTimeSignature, SignatureExpired):
        return False
    return email

@auth_bp.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    email = confirm_reset_token(token)
    if not email:
        flash('Le lien de réinitialisation est invalide ou a expiré.', 'danger')
        return redirect(url_for('auth.forgot_password'))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        password = form.password.data
        update_password(email, password)
        flash('Votre mot de passe a été mis à jour!', 'success')
        return redirect(url_for('auth.login'))
    return render_template('reset_password.html', form=form)

def update_password(email, password):
    user = User.objects(email=email).first()
    user.set_password(password)
    user.save()
