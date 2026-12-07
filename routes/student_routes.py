from flask import Blueprint, request, render_template, redirect, url_for, flash, session, jsonify
from models.student import * 
from models.user import * 
from models.educator import * 
from models.student import  * 
from models.exam import * 
from models.admin import *
from models.educator import StudyMaterial
from werkzeug.security import generate_password_hash, check_password_hash

student_bp = Blueprint('student', __name__)

import re
from datetime import datetime


@student_bp.route('/about')
def about():
    return render_template('student/about.html')


# Add validation helper functions
def validate_name(name):
    """Validate name contains only letters and spaces"""
    return bool(re.match(r'^[A-Za-z\s]{2,50}$', name))

def validate_username(username):
    """Validate username contains only letters and underscores, 4-20 chars"""
    return bool(re.match(r'^[A-Za-z_]{4,20}$', username))

def validate_password(password):
    """
    Validate password meets requirements:
    - At least 8 characters
    - Contains uppercase and lowercase
    - Contains at least one number
    - Contains at least one special character
    """
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False
    return True

def validate_email(email):
    """Validate email format"""
    return bool(re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email))

def validate_date(date_str):
    """Validate date format and age (must be at least 15 years old)"""
    try:
        dob = datetime.strptime(date_str, '%Y-%m-%d')
        age = (datetime.now() - dob).days / 365
        return age >= 15
    except ValueError:
        return False

@student_bp.route('/signup', methods=['GET', 'POST'])
def signup(): 
    if request.method == 'POST':
        # Get form data
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        email = request.form.get('email', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        dob = request.form.get('dob')
        gender = request.form.get('gender')
        stream = request.form.get('Stream', '').strip()  # Ensure stream is retrieved correctly

        # Validation checks
        errors = []

        if not validate_name(first_name):
            errors.append('First name must contain only letters and be 2-50 characters long')
        
        if not validate_name(last_name):
            errors.append('Last name must contain only letters and be 2-50 characters long')

        if not validate_username(username):
            errors.append('Username must be 4-20 characters long and contain only letters and underscores')

        if not validate_email(email):
            errors.append('Invalid email format')

        if not validate_password(password):
            errors.append('Password must be at least 8 characters long and contain uppercase, lowercase, number, and special character')

        if password != confirm_password:
            errors.append('Passwords do not match')

        if not validate_date(dob):
            errors.append('You must be at least 15 years old to register')

        if not gender in ['Male', 'Female', 'Other']:
            errors.append('Please select a valid gender')

        # Check if user already exists
        if User.query.filter_by(email=email).first():
            errors.append('Email already registered')

        if User.query.filter_by(username=username).first():
            errors.append('Username already taken')

        if errors:
            for error in errors:
                flash(error, 'error')
            return redirect(url_for('student.signup'))

        try:
            # Create new user with hashed password
            new_user = User(
                email=email,
                username=username,
                password=password,
                role='student',
                profile_complete=False,
                name=f"{first_name} {last_name}"
            )
            db.session.add(new_user)
            db.session.flush()

            # Create student profile
            new_student = Student(
                user_id=new_user.id,
                name=f"{first_name} {last_name}",
                stream=stream,  # Ensure stream is passed correctly
                dob=datetime.strptime(dob, '%Y-%m-%d'),
                gender=gender
            )
            db.session.add(new_student)
            db.session.commit()

            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('student.login'))

        except Exception as e:
            db.session.rollback()
            flash(f'Registration failed: {str(e)}', 'error')
            return redirect(url_for('student.signup'))

    return render_template('student_signup.html')

@student_bp.route('/login', methods=['GET', 'POST'])
def login(): 
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Log the incoming request data for debugging purposes
        print(f"Attempting to log in with Username: {username}")

        # Find user by username
        user = User.query.filter_by(username=username).first()

        if not user:
            flash('User not found!', 'error')
            print(f"User not found with username: {username}")
            return redirect(url_for('student_login'))

        if user.password != password:
            flash('Invalid password!', 'error')
            print(f"Invalid password for user: {username}")
            return redirect(url_for('student_login'))

        if user.role != 'student':
            flash('Invalid account type!', 'error')
            print(f"Invalid account type for username: {username}, Role: {user.role}")
            return redirect(url_for('student_login'))

        # Get student profile
        student = Student.query.filter_by(user_id=user.id).first()
        if not student:
            flash('Student profile not found!', 'error')
            print(f"No student profile found for user ID: {user.id}")
            return redirect(url_for('student_login'))

        # Store user info in session
        session['user_id'] = user.id
        session['role'] = 'student'
        session['name'] = user.name

        flash('Login successful!', 'success')
        print(f"Login successful for user: {username}")

        return redirect(url_for('student.dashboard'))

    return render_template('student_login.html')

@student_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session or session['role'] != 'student':
        flash('Please login first!', 'error')
        return redirect(url_for('student.login'))

    student = Student.query.filter_by(user_id=session['user_id']).first()
    exams = Exam.query.filter_by(stream=student.stream).all()

    # Import mail here to avoid circular import
    from app import mail
    from flask_mail import Message

    # Check if the reminder email has already been sent in this session
    if 'email_sent' not in session:
        # Send reminder email about the exam dates
        if exams:
            exam_details = "\n".join([f"{exam.name} on {exam.official_date.strftime('%Y-%m-%d')}" for exam in exams if exam.official_date])
            msg = Message(
                subject="Exam Reminder",
                recipients=[student.user.email],  # Corrected attribute access
                body=f"Dear {student.name},\n\nHere are your upcoming exams:\n{exam_details}\n\nBest of luck!\nExam Navigator Team"
            )
            mail.send(msg)
            session['email_sent'] = True  # Set the flag in the session

    return render_template('student/student_dashboard.html', student=student, exams=exams)

@student_bp.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('student.login'))







@student_bp.route('/mock-test/<int:test_id>/attempt', methods=['GET', 'POST'])
def attempt_mock_test(test_id):
    if 'user_id' not in session:
        return redirect(url_for('student.login'))
        
    test = MockTest.query.get_or_404(test_id)
    student = Student.query.filter_by(user_id=session['user_id']).first()
    
    if request.method == 'POST':
        score = 0
        total_questions = len(test.questions)
        
        for question in test.questions:
            answer = request.form.get(f'q{question.id}')
            if answer == question.correct_answer:
                score += 1
            elif answer:  # Wrong answer
                score -= test.negative_marking
                
        percentage = (score / total_questions) * 100
        
        response = MockTestResponse(
            student_id=student.id,
            test_id=test_id,
            score=percentage
        )
        db.session.add(response)
        db.session.commit()
        
        flash(f'Test completed! Your score: {percentage:.2f}%', 'success')
        return redirect(url_for('student.view_progress'))
        
    return render_template('student/attempt_test.html', test=test)

@student_bp.route('/select_mock_test', methods=['GET', 'POST'])
def select_mock_test():
    if request.method == 'POST':
        test_id = request.form['test_id']
        return redirect(url_for('student.start_mock_test', test_id=test_id))
    
    mock_tests = MockTest.query.filter_by(is_active=True).all()
    return render_template('student/select_mock_test.html', mock_tests=mock_tests)

@student_bp.route('/start_mock_test/<int:test_id>', methods=['GET', 'POST'])
def start_mock_test(test_id):
    test = MockTest.query.get_or_404(test_id)
    questions = MockTestQuestion.query.filter_by(test_id=test_id).all()
    return render_template('student/mock_test.html', test_id=test_id, questions=questions, duration=test.duration)


    
@student_bp.route('/take_mock_test', methods=['POST'])
def take_mock_test():
    test_id = request.form['test_id']
    score = 0
    total_questions = 0
    student_id = session.get('user_id')  # Replace with session data
    duration = int(request.form['duration'])

    test = MockTest.query.get_or_404(test_id)
    for question in test.questions:
        total_questions += 1
        answer = request.form.get(f'q{question.id}')
        if answer == question.correct_answer:
            score += 1
        elif answer:  # Wrong answer
            score -= test.negative_marking

    percentage = (score / total_questions) * 100

    new_response = MockTestResponse(test_id=test_id, score=percentage, student_id=student_id)
    db.session.add(new_response)
    db.session.commit()
    flash(f'Test completed! Your score: {percentage:.2f}%', 'success')
    return redirect(url_for('student.view_progress'))

@student_bp.route('/mock_tests', methods=['GET', 'POST'])
def mock_tests():
    mock_tests = MockTest.query.filter_by(is_active=True).all()
    questions = MockTestQuestion.query.filter_by(test_id=mock_tests[0].id).all() if mock_tests else []
    return render_template('student/mock_test.html', mock_tests=mock_tests, questions=questions)

@student_bp.route('/study_materials', methods=['GET'])
def study_materials():
    if 'user_id' not in session:
        return redirect(url_for('student.login'))
    
    student = Student.query.filter_by(user_id=session['user_id']).first()
    exams = Exam.query.filter_by(stream=student.stream).all()
    
    exam_id = request.args.get('exam_id')
    category = request.args.get('category')
    
    if exam_id:
        if category:
            materials = StudyMaterial.query.filter_by(exam_id=exam_id, category=category).all()
        else:
            materials = StudyMaterial.query.filter_by(exam_id=exam_id).all()
    else:
        materials = []
    
    return render_template('student/study_materials.html', materials=materials, exams=exams)

@student_bp.route('/progress')
def view_progress():
    if 'user_id' not in session:
        return redirect(url_for('student.login'))
        
    student = Student.query.filter_by(user_id=session['user_id']).first()
    
    # Get mock test performance
    test_scores = MockTestResponse.query.filter_by(student_id=student.id).all()
    
    # Get study engagement
    timetables = StudyTimetable.query.filter_by(student_id=student.id).all()
    
    # Calculate statistics
    avg_score = sum(response.score for response in test_scores) / len(test_scores) if test_scores else 0
    total_study_hours = sum(table.daily_hours for table in timetables)
    
    return render_template('student/progress.html',
                         student=student,
                         test_scores=test_scores,
                         timetables=timetables,
                         avg_score=avg_score,
                         total_study_hours=total_study_hours)


@student_bp.route('/study_timetable', methods=['GET', 'POST'])
def study_timetable():
    if request.method == 'POST':
        exam_id = request.form['exam_id']
        subject = request.form['subject']
        study_hours = int(request.form['study_hours'])
        recommended_hours = int(request.form['recommended_hours'])
        start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d')
        end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%d')
        priority = int(request.form['priority'])
        student_id = session.get('user_id')  # Replace with session data

        new_timetable = StudyTimetable(
            subject=subject,
            daily_hours=study_hours, 
            start_date=start_date,
            end_date=end_date,
            priority_level=priority,
            student_id=student_id,
            exam_id=exam_id
        )
        db.session.add(new_timetable)
        db.session.commit()
        return redirect(url_for('student.study_timetable'))
    
    student_id = session.get('user_id')  # Replace with session data
    student = Student.query.filter_by(user_id=student_id).first()
    timetables = StudyTimetable.query.filter_by(student_id=student_id).all()
    exams = Exam.query.filter_by(stream=student.stream).all()

    # Automated recommendations
    mock_tests = MockTestResponse.query.filter_by(student_id=student_id).all()
    avg_score = sum(test.score for test in mock_tests) / len(mock_tests) if mock_tests else 0
    remaining_days = (datetime.strptime('2023-12-31', '%Y-%m-%d') - datetime.now()).days  # Example exam date

    recommended_hours = max(1, (100 - avg_score) / 10)  # Example recommendation logic

    return render_template('student/study_timetable.html', timetables=timetables, exams=exams, recommended_hours=recommended_hours, remaining_days=remaining_days)

@student_bp.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        test_id = request.form['test_id']
        feedback_text = request.form['feedback_text']
        student_id = 1  # Example student ID (Replace with session data)

        new_feedback = Feedback(test_id=test_id, feedback_text=feedback_text, user_id=student_id)
        db.session.add(new_feedback)
        db.session.commit()
        return redirect(url_for('student.feedback'))
    
    feedbacks = Feedback.query.filter_by(user_id=1).all()  # Example student ID (Replace with session data)
    return render_template('student/feedback.html', feedbacks=feedbacks)

@student_bp.route('/study_materials/<int:material_id>/react', methods=['POST'])
def react_to_material(material_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Login required'}), 401
    
    reaction = request.json.get('reaction')  # 'like' or 'dislike'
    print(f"Received reaction: {reaction} for material ID: {material_id}")
    student = Student.query.filter_by(user_id=session['user_id']).first()
    material = StudyMaterial.query.get_or_404(material_id)
    
    # Check existing reaction
    existing = StudyMaterialReaction.query.filter_by(
        student_id=student.id,
        material_id=material_id
    ).first()
    
    if existing:
        if existing.is_like:
            material.likes -= 1
        else:
            material.dislikes -= 1
        db.session.delete(existing)
        
    new_reaction = StudyMaterialReaction(
        student_id=student.id,
        material_id=material_id,
        is_like=(reaction == 'like')
    )
    db.session.add(new_reaction)
    
    if reaction == 'like':
        material.likes += 1
    else:
        material.dislikes += 1
    
    # Check for auto-removal threshold
    if material.dislikes >= 20:
        material.is_active = False
        flash('Material has been automatically removed due to negative feedback', 'info')
    
    db.session.commit()
    return jsonify({'status': 'success', 'likes': material.likes, 'dislikes': material.dislikes})




@student_bp.route('/timetable/manage', methods=['GET', 'POST'])
def manage_timetable():
    if 'user_id' not in session:
        return redirect(url_for('student.login'))
        
    student = Student.query.filter_by(user_id=session['user_id']).first()
    
    if request.method == 'POST':
        subject = request.form.get('subject')
        daily_hours = float(request.form.get('daily_hours'))
        start_date = datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date()
        end_date = datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date()
        priority = int(request.form.get('priority', 1))
        
        new_schedule = StudyTimetable(
            student_id=student.id,
            subject=subject,
            daily_hours=daily_hours,
            start_date=start_date,
            end_date=end_date,
            priority_level=priority
        )
        db.session.add(new_schedule)
        db.session.commit()
        
        flash('Study schedule added successfully!', 'success')
        return redirect(url_for('student.manage_timetable'))
        
    timetables = StudyTimetable.query.filter_by(student_id=student.id).all()
    return render_template('student/timetable.html', timetables=timetables)

@student_bp.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    test_id = request.form['test_id']
    difficulty = request.form['difficulty']
    fairness = request.form['fairness']
    errors = request.form['errors']
    student_id = session.get('user_id')  # Replace with session data

    new_feedback = Feedback(
        test_id=test_id,
        difficulty=difficulty,
        fairness=fairness,
        errors=errors,
        student_id=student_id
    )
    db.session.add(new_feedback)
    db.session.commit()
    flash('Feedback submitted successfully!', 'success')
    return redirect(url_for('student.view_progress'))

@student_bp.route('/view_feedbacks')
def view_feedbacks():
    if 'user_id' not in session:
        return redirect(url_for('student.login'))
    
    student_id = session.get('user_id')
    feedbacks = Feedback.query.filter_by(student_id=student_id).all()
    return render_template('student/view_feedbacks.html', feedbacks=feedbacks)
 

from flask import jsonify

@student_bp.route('/get_exam_dates/<int:exam_id>', methods=['GET'])
def get_exam_dates(exam_id):
    try:
        # Print the incoming request
        print(f"Received request to fetch exam dates for exam_id: {exam_id}")

        # Try to retrieve the exam from the database
        exam = Exam.query.get_or_404(exam_id)

        # Print the retrieved exam details
        print(f"Exam fetched: {exam.name}")
        print(f"Tentative Date: {exam.tentative_date}")
        print(f"Official Date: {exam.official_date}")

        # Prepare the response data
        response_data = {
            'tentative_date': exam.tentative_date.strftime('%Y-%m-%d') if exam.tentative_date else None,
            'official_date': exam.official_date.strftime('%Y-%m-%d') if exam.official_date else None
        }

        # Print the response data before sending it
        print(f"Response Data: {response_data}")

        # Return the JSON response
        return jsonify(response_data)
    except Exception as e:
        print(f"Error fetching exam dates: {e}")
        return jsonify({'error': 'Error fetching exam dates'}), 500


