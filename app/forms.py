from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, FileField, BooleanField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp
from flask_wtf.file import FileRequired

class SignupForm(FlaskForm):
    username = StringField('Nom d\'utilisateur', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Mot de passe', validators=[
        DataRequired(),
        Length(min=8, message='Le mot de passe doit contenir au moins 8 caractères.'),
        Regexp('(?=.*[A-Z])', message='Le mot de passe doit contenir au moins une majuscule.'),
        Regexp('(?=.*\d)', message='Le mot de passe doit contenir au moins un chiffre.'),
        EqualTo('confirm_password', message='Les mots de passe doivent correspondre')
    ])
    confirm_password = PasswordField('Répétez le mot de passe', validators=[DataRequired()])
    submit = SubmitField('Créer un compte')

class LoginForm(FlaskForm):
    email = StringField('Adresse e-mail', validators=[DataRequired(), Email()])
    password = PasswordField('Mot de passe', validators=[DataRequired()])
    remember_me = BooleanField('Se souvenir de moi')
    submit = SubmitField('Se connecter')

class AdminLoginForm(FlaskForm):
    username = StringField('Nom d\'utilisateur', validators=[DataRequired()])
    password = PasswordField('Mot de passe', validators=[DataRequired()])
    remember_me = BooleanField('Se souvenir de moi')
    submit = SubmitField('Se connecter')

class ProcessWithApiForm(FlaskForm):
    video = FileField('Fichier vidéo', validators=[FileRequired()])
    api_key = StringField('Clé API', validators=[DataRequired()])
    submit = SubmitField('Traiter la vidéo')

class ProcessWithoutApiForm(FlaskForm):
    video = FileField('Fichier vidéo', validators=[FileRequired()])
    submit = SubmitField('Traiter la vidéo')

class UserForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Mot de passe', validators=[
        DataRequired(),
        Length(min=8, message='Le mot de passe doit contenir au moins 8 caractères.'),
        Regexp('(?=.*[A-Z])', message='Le mot de passe doit contenir au moins une majuscule.'),
        Regexp('(?=.*\d)', message='Le mot de passe doit contenir au moins un chiffre.'),
        EqualTo('confirm', message='Les mots de passe doivent correspondre')
    ])
    confirm = PasswordField('Répétez le mot de passe', validators=[DataRequired()])
    is_admin = BooleanField('Administrateur')
    submit = SubmitField('Enregistrer')

class SearchForm(FlaskForm):
    search_term = StringField('Rechercher', validators=[DataRequired()])
    filter_by = SelectField('Filtrer par', choices=[('username', 'Nom d\'utilisateur'), ('email', 'Email'), ('role', 'Rôle')])
    submit = SubmitField('Rechercher')

class ForgotPasswordForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Réinitialiser le mot de passe')

class ResetPasswordForm(FlaskForm):
    password = PasswordField('Nouveau mot de passe', validators=[
        DataRequired(),
        EqualTo('confirm_password', message='Les mots de passe doivent correspondre')
    ])
    confirm_password = PasswordField('Confirmez le mot de passe')
    submit = SubmitField('Changer le mot de passe')