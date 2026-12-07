from datetime import datetime
from flask_login import UserMixin
from . import db
from models.user import * 
from models.educator import * 
from models.student import  * 
from models.exam import * 
from models.admin import *

class User(db.Model, UserMixin):
    __tablename__ = 'users'  # Explicitly define the table name
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(100), unique=True, nullable=False)  # Make username unique
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'educator' or 'student'
    name = db.Column(db.String(100), nullable=False)
    profile_complete = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (
        db.UniqueConstraint('email', name='uq_user_email'),
        db.UniqueConstraint('username', name='uq_user_username'),  # Add unique constraint for username
    )
