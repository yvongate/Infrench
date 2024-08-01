from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, FileField, BooleanField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo
from flask_wtf.file import FileRequired

class SignupForm(FlaskForm):
    username = StringField('Nom d\'utilisateur', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Mot de passe', validators=[DataRequired()])
    confirm_password = PasswordField('Confirmer le mot de passe', validators=[DataRequired(), EqualTo('password', message='Les mots de passe doivent correspondre')])
    submit = SubmitField('S\'inscrire')

class LoginForm(FlaskForm):
    username = StringField('Nom d\'utilisateur', validators=[DataRequired()])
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
    username = StringField('Nom d\'utilisateur', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Mot de passe', validators=[
        DataRequired(),
        EqualTo('confirm', message='Les mots de passe doivent correspondre')
    ])
    confirm = PasswordField('Répétez le mot de passe')
    is_admin = BooleanField('Administrateur')  # Champ pour spécifier si l'utilisateur est un administrateur
    submit = SubmitField('Enregistrer')

class SearchForm(FlaskForm):
    search_term = StringField('Rechercher', validators=[DataRequired()])
    filter_by = SelectField('Filtrer par', choices=[('username', 'Nom d\'utilisateur'), ('email', 'Email'), ('role', 'Rôle')])
    submit = SubmitField('Rechercher')

