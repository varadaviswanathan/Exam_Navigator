from flask import Blueprint, request, render_template, redirect, url_for, flash, session
import os
import csv
from datetime import datetime

from models.user import * 
from models.educator import Educator
from models.student import  * 
from models.exam import Exam  # Ensure Exam model is imported
from models.admin import *

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Find user by email
        user = Admin.query.filter_by(email=email).first()
        print(user)
        
        if not user:
            flash('User not found!', 'error')
            return redirect(url_for('admin.login'))

        if not user.password == password:
            flash('Invalid password!', 'error')
            return redirect(url_for('admin.login'))
        # Store user info in session
        session['user_id'] = user.id
        session['role'] = 'admin' 

        flash('Login successful!', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/admin_login.html')

@admin_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('admin.login'))
    
    study_materials = StudyMaterial.query.all()
    
    return render_template('admin/admin_dashboard.html', study_materials=study_materials)

@admin_bp.route('/verify_educator/<int:educator_id>', methods=['POST'])
def verify_educator(educator_id):
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('admin.login'))
    admin = Admin.query.get(session['user_id'])
    admin.verify_educator(educator_id)
    flash('Educator verified successfully!', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/monitor_educator_activities')
def monitor_educator_activities():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('admin.login'))
    educators = Educator.query.all()
    return render_template('admin/monitor_educator_activities.html', educators=educators)

@admin_bp.route('/manage_exam_dates', methods=['GET', 'POST'])
def manage_exam_dates():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('admin.login'))
    if request.method == 'POST':
        exam_id = request.form.get('exam_id')
        tentative_date_str = request.form.get('tentative_date')
        official_date_str = request.form.get('official_date')
        
        # Convert date strings to Python date objects
        tentative_date = datetime.strptime(tentative_date_str, '%Y-%m-%d').date() if tentative_date_str else None
        official_date = datetime.strptime(official_date_str, '%Y-%m-%d').date() if official_date_str else None
        
        admin = Admin.query.get(session['user_id'])
        admin.manage_exam_dates(exam_id, tentative_date, official_date)
        flash('Exam dates updated successfully!', 'success')
        return redirect(url_for('admin.dashboard'))
    streams = db.session.query(Exam.stream).distinct().all()
    exams = Exam.query.all()
    return render_template('admin/manage_exam_dates.html', streams=streams, exams=exams)



@admin_bp.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('admin.login'))



@admin_bp.route('/add_exam', methods=['GET', 'POST'])
def add_exam():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('admin.login'))
    if request.method == 'POST':
        name = request.form.get('name')
        stream = request.form.get('stream')
        description = request.form.get('description')
        tentative_date_str = request.form.get('tentative_date')
        official_date_str = request.form.get('official_date')
        
        # Convert date strings to Python date objects
        tentative_date = datetime.strptime(tentative_date_str, '%Y-%m-%d').date() if tentative_date_str else None
        official_date = datetime.strptime(official_date_str, '%Y-%m-%d').date() if official_date_str else None
        
        new_exam = Exam(
            name=name,
            stream=stream,
            description=description,
            tentative_date=tentative_date,
            official_date=official_date
        )
        db.session.add(new_exam)
        db.session.commit()
        flash('New exam added successfully!', 'success')
        return redirect(url_for('admin.view_exams'))
    return render_template('admin/add_exam.html')

@admin_bp.route('/view_exams', methods=['GET', 'POST'])
def view_exams():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('admin.login'))
    
    if request.method == 'POST':
        search_query = request.form.get('search_query')
        selected_stream = request.form.get('stream')
        exams = Exam.query.filter(Exam.name.ilike(f'%{search_query}%'))
        if selected_stream:
            exams = exams.filter_by(stream=selected_stream)
        exams = exams.all()
    else:
        exams = Exam.query.all()
    
    streams = db.session.query(Exam.stream).distinct().all()
    return render_template('admin/view_exams.html', exams=exams, streams=streams)

@admin_bp.route('/user_reports')
def user_reports():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('admin.login'))
    
    # Fetch student activities
    student_activities = db.session.query(Student.id, Student.name, db.func.count(MockTestResponse.id).label('test_count')).join(MockTestResponse).group_by(Student.id).all()
    
    # Count of educators
    educator_count = Educator.query.count()
    
    # Average scores
    avg_scores = db.session.query(MockTestResponse.test_id, db.func.avg(MockTestResponse.score).label('avg_score')).group_by(MockTestResponse.test_id).all()
    
    return render_template('admin/user_reports.html', student_activities=student_activities, educator_count=educator_count, avg_scores=avg_scores)

@admin_bp.route('/deactivate_educator/<int:educator_id>', methods=['POST'])
def deactivate_educator(educator_id):
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('admin.login'))
    admin = Admin.query.get(session['user_id'])
    admin.deactivate_educator(educator_id)
    flash('Educator deactivated successfully!', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/remove_educator/<int:educator_id>', methods=['POST'])
def remove_educator(educator_id):
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('admin.login'))
    admin = Admin.query.get(session['user_id'])
    admin.remove_educator(educator_id)
    flash('Educator removed successfully!', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/view_feedbacks')
def view_feedbacks():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('admin.login'))
    feedbacks = Feedback.query.all()
    return render_template('admin/view_feedbacks.html', feedbacks=feedbacks)