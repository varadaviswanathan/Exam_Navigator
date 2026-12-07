from datetime import datetime
from . import db

from models.user import * 
from models.student import  * 
from models.exam import * 
from models.admin import *

 
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def verify_educator(self, educator_id):
        from .educator import Educator  # Late import to avoid circular dependency
        educator = Educator.query.get(educator_id)
        if educator:
            educator.verification_status = "verified"
            db.session.commit()

    def deactivate_educator(self, educator_id):
        from .educator import Educator  # Late import to avoid circular dependency
        educator = Educator.query.get(educator_id)
        if educator:
            educator.verification_status = "deactivated"
            db.session.commit()

    def remove_educator(self, educator_id):
        from .educator import Educator  # Late import to avoid circular dependency
        educator = Educator.query.get(educator_id)
        if educator:
            db.session.delete(educator)
            db.session.commit()

    def manage_exam_dates(self, exam_id, tentative_date, official_date):
        from .exam import Exam  # Ensure Exam model is imported

        exam = Exam.query.get(exam_id)
        if exam:
            exam.tentative_date = tentative_date
            exam.official_date = official_date
            db.session.commit()

