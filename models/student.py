from datetime import datetime
from . import db

from models.user import * 
from models.educator import * 
from models.student import  * 
from models.exam import * 
from models.admin import *

class Student(db.Model):
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', name='fk_students_users'), nullable=False)  # Correct table name
    name = db.Column(db.String(100), nullable=False)
    stream = db.Column(db.String(50), nullable=False)
    dob = db.Column(db.Date, nullable=False)  # Add this line
    gender = db.Column(db.String(10), nullable=False)  # Add this line

    # Relationships
    user = db.relationship('User', backref='student', lazy=True)  # Add this line
    progress = db.relationship('StudentProgress', backref='student', lazy=True)
    timetables = db.relationship('StudyTimetable', backref='student', lazy=True)
    likes_dislikes = db.relationship('StudyMaterialReaction', backref='student', lazy=True)
    mock_responses = db.relationship('MockTestResponse', backref='student', lazy=True)

class StudentProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', name='fk_student_progress_students'), nullable=False)
    mock_test_id = db.Column(db.Integer, db.ForeignKey('mock_tests.id', name='fk_student_progress_mock_tests'), nullable=False)
    score = db.Column(db.Float, nullable=False)
    study_hours = db.Column(db.Integer, nullable=False)
    feedback = db.Column(db.String(255), nullable=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    mock_test = db.relationship('MockTest', backref='progress')

class StudyMaterialReaction(db.Model):
    __tablename__ = 'study_material_reactions'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', name='fk_study_material_reactions_students'), nullable=False)
    material_id = db.Column(db.Integer, db.ForeignKey('study_materials.id', name='fk_study_material_reactions_study_materials'), nullable=False)
    is_like = db.Column(db.Boolean, nullable=False)  # True for like, False for dislike
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class StudyTimetable(db.Model):
    __tablename__ = 'study_timetables'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', name='fk_study_timetables_students'), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id', name='fk_study_timetables_exams'))
   
    subject = db.Column(db.String(100), nullable=False)
    daily_hours = db.Column(db.Float, nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    priority_level = db.Column(db.Integer, default=1)  # 1-5 priority scale
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MockTestResponse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', name='fk_mock_test_response_students'), nullable=False)  # Correct table name
    test_id = db.Column(db.Integer, db.ForeignKey('mock_tests.id', name='fk_mock_test_response_mock_tests'), nullable=False)
    score = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def calculate_score(self, correct_answers, total_questions, negative_marking):
        score = 0
        for answer in correct_answers:
            if answer['is_correct']:
                score += 1
            elif answer['is_incorrect']:
                score -= negative_marking
        return (score / total_questions) * 100