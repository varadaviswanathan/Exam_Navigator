from datetime import datetime
from . import db

from models.user import * 
from models.educator import * 
from models.student import  * 
from models.exam import * 
from models.admin import *

class Exam(db.Model):
    __tablename__ = 'exams'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    stream = db.Column(db.String(50), nullable=False) 
    tentative_date = db.Column(db.Date, nullable=True)
    official_date = db.Column(db.Date, nullable=True)
    description = db.Column(db.Text)
 
class MockTest(db.Model):
    __tablename__ = 'mock_tests'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id', name='fk_mock_tests_exams'))
    educator_id = db.Column(db.Integer, db.ForeignKey('educators.id', name='fk_mock_tests_educators'))
    duration = db.Column(db.Integer, nullable=False)
    negative_marking = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    responses = db.relationship('MockTestResponse', backref='mock_test', lazy=True)
    questions = db.relationship('MockTestQuestion', backref='mock_test', lazy=True)

    def upload_questions(self, questions):
        for question in questions:
            new_question = MockTestQuestion(
                test_id=self.id,
                question_text=question['question_text'],
                option_a=question['option_a'],
                option_b=question['option_b'],
                option_c=question['option_c'],
                option_d=question['option_d'],
                correct_answer=question['correct_answer']
            )
            db.session.add(new_question)
        db.session.commit()

class MockTestQuestion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, db.ForeignKey('mock_tests.id', name='fk_mock_test_questions_mock_tests'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=False)
    option_d = db.Column(db.String(255), nullable=False)
    correct_answer = db.Column(db.String(1), nullable=False)  # A, B, C, or D

class Feedback(db.Model):
    __tablename__ = 'feedback'
    
    id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, db.ForeignKey('mock_tests.id', name='fk_feedback_mock_tests'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', name='fk_feedback_students'), nullable=False)
    difficulty = db.Column(db.String(50), nullable=False)
    fairness = db.Column(db.String(50), nullable=False)
    errors = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

