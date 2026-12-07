from . import db
from datetime import datetime

class Educator(db.Model):
    __tablename__ = 'educators'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', name='fk_educators_users'), nullable=False)  # Correct table name
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id', name='fk_exams_exams'))  # Ensure this line is present
    name = db.Column(db.String(100), nullable=False)
    qualifications = db.Column(db.Text, nullable=False)
    certificate_path = db.Column(db.String(255), nullable=False)
    verification_status = db.Column(db.String(20), default='pending')
    deletion_strikes = db.Column(db.Integer, default=0)

class StudyMaterial(db.Model):
    __tablename__ = 'study_materials'
    
    id = db.Column(db.Integer, primary_key=True)
    educator_id = db.Column(db.Integer, db.ForeignKey('educators.id', name='fk_study_materials_educators'))
    title = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(20), nullable=False)  # notes, pyq, syllabus
    file_path = db.Column(db.String(255), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id', name='fk_study_materials_exams'))
    likes = db.Column(db.Integer, default=0)
    dislikes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)