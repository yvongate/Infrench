from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from mongoengine import Document, fields
from bson import ObjectId

class User(Document, UserMixin):
    username = fields.StringField(max_length=64, unique=True, required=True)
    email = fields.EmailField(max_length=120, unique=True, required=True)
    password_hash = fields.StringField(max_length=256, required=True)
    is_admin = fields.BooleanField(default=False)
    is_verified = fields.BooleanField(default=False)
    creation_date = fields.DateTimeField(default=datetime.utcnow)
    last_login = fields.DateTimeField()
    videos = fields.ListField(fields.ReferenceField('Video'))
    activities = fields.ListField(fields.ReferenceField('Activity'))
    videos_processed = fields.ListField(fields.ReferenceField('VideoProcessed'))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': str(self.id),
            'username': self.username,
            'email': self.email,
            'is_verified': self.is_verified,
            'password_hash': self.password_hash,
            'is_admin': self.is_admin,
            'creation_date': self.creation_date,
            'last_login': self.last_login
        }

    def __repr__(self):
        return f'<User {self.email}>'

class Video(Document):
    original_filename = fields.StringField(max_length=128, required=True)
    filename = fields.StringField(max_length=128, required=True)
    upload_date = fields.DateTimeField(default=datetime.utcnow)
    user_id = fields.ReferenceField(User, required=True)

    def __repr__(self):
        return f'<Video {self.filename}>'

class Activity(Document):
    action = fields.StringField(max_length=128, required=True)
    timestamp = fields.DateTimeField(default=datetime.utcnow)
    user_id = fields.ReferenceField(User, required=True)

    def __repr__(self):
        return f'<Activity {self.action}>'

class VideoProcessed(Document):
    original_filename = fields.StringField(max_length=128, required=True)
    translated_filename = fields.StringField(max_length=128, required=True)
    timestamp = fields.DateTimeField(default=datetime.utcnow)
    processor_id = fields.ReferenceField(User, required=True)

    def __repr__(self):
        return f'<VideoProcessed {self.translated_filename}>'

def load_user(user_id):
    try:
        user_data = User.objects.get(id=ObjectId(user_id))
        return user_data
    except User.DoesNotExist:
        return None
