from flask import Blueprint, request, render_template, redirect, url_for, flash, session
import os
import csv

from models.user import * 
from models.educator import * 
from models.student import  * 
from models.exam import * 
from models.admin import *

educator_bp = Blueprint('educator', __name__)

# Configure upload folder
UPLOAD_FOLDER = 'static/uploads/certificates'
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@educator_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        # Get form data
        username = request.form.get('username')
        fullname = request.form.get('fullname')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm-password')
        gender = request.form.get('gender')
        qualification = request.form.get('qualification')
        certificate = request.files.get('certificate')
        selected_exam_id = request.form.get('exam')  # Get the selected exam ID


        # Validate data
        if not all([fullname, username, email, password, confirm_password, gender, qualification, certificate]):
            flash('All fields are required!', 'error')
            return redirect(url_for('educator.signup'))

        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('educator.signup'))

        # Check if educator already exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'error')
            return redirect(url_for('educator.signup'))

        # Handle certificate upload
        if certificate and allowed_file(certificate.filename):
            filename =  certificate.filename
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            certificate.save(filepath)
        else:
            flash('Invalid certificate file!', 'error')
            return redirect(url_for('educator.signup'))

        try:
            # Create new user
            new_user = User(
                username=username,
                email=email,
                password=password,
                role='educator',
                name=fullname
            )
            db.session.add(new_user)
            db.session.flush()

            # Create educator profile
            new_educator = Educator(
                user_id=new_user.id,
                name=fullname,
                qualifications=qualification,
                certificate_path=filepath,
                verification_status='pending',
                exam_id=selected_exam_id  # Store selected exam ID
            )
            db.session.add(new_educator)
            db.session.commit()

            flash('Registration successful! Please wait for admin verification.', 'success')
            return redirect(url_for('educator.login'))

        except Exception as e:
            db.session.rollback()
            flash(f'Registration failed: {str(e)}', 'error')
            return redirect(url_for('educator.signup'))
    # Fetch all exams from the database
    exams = Exam.query.all()

    # Check if no exams are found
    if not exams:
        flash('No exams available. Please try again later.', 'error')
        return redirect(url_for('educator.signup'))  # You can redirect to another page or stay on the current one

    return render_template('educator/educator_signup_page.html' , exams=exams)

@educator_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Find user by email
        user = User.query.filter_by(email=email).first()

        if not user or user.role != 'educator':
            flash('Invalid email or account type!', 'error')
            return redirect(url_for('educator.login'))

        if not user.password == password:
            flash('Invalid password!', 'error')
            return redirect(url_for('educator.login'))

        # Get educator profile
        educator = Educator.query.filter_by(user_id=user.id).first()

        if not educator:
            flash('Educator profile not found!', 'error')
            return redirect(url_for('educator.login'))

        if educator.verification_status != 'verified':
            flash('Your account is pending verification by admin!', 'warning')
            return redirect(url_for('educator.login'))

        # Store user info in session
        session['user_id'] = user.id
        session['role'] = 'educator'
        session['name'] = user.name

        flash('Login successful!', 'success')
        return redirect(url_for('educator.dashboard'))

    return render_template('educator/educator_login.html')

@educator_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    
    educator_id = session.get('user_id')
    study_materials = StudyMaterial.query.filter_by(educator_id=educator_id).all()
    
    return render_template('educator/educator_dashboard.html', study_materials=study_materials)

@educator_bp.route('/upload_material', methods=['GET', 'POST'])
def upload_material():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    if request.method == 'POST':
        title = request.form['title']
        category = request.form['category']
        file = request.files['file_path']
        educator_id = session.get('user_id')
        print(educator_id)
        if educator_id:
            exam_id = Educator.query.filter_by(user_id=educator_id).first().exam_id

            print("educator,,,,,,,,,,,,,,,,,,,",exam_id)
             

        if file and allowed_file(file.filename):
            filename = file.filename
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)

            new_material = StudyMaterial(
                title=title,
                category=category,
                file_path=filepath,
                educator_id=educator_id,
                exam_id=exam_id,
                is_active=True
            )
            db.session.add(new_material)
            db.session.commit()
            flash('Material uploaded successfully!', 'success')
        else:
            flash('Invalid file format!', 'error')

        return redirect(url_for('educator.upload_material'))

    return render_template('educator/upload_material.html')

@educator_bp.route('/manage_mock_tests', methods=['GET', 'POST'])
def manage_mock_tests():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    if request.method == 'POST':
        title = request.form['title']
        exam_id = request.form['exam_id']
        duration = int(request.form['duration'])
        negative_marking = float(request.form['negative_marking'])
        educator_id = session.get('user_id')

        new_mock_test = MockTest(
            title=title,
            exam_id=exam_id,
            duration=duration,
            negative_marking=negative_marking,
            educator_id=educator_id
        )
        db.session.add(new_mock_test)
        db.session.commit()
        flash('Mock test created successfully!', 'success')
        return redirect(url_for('educator.manage_mock_tests'))

    educator_id = session.get('user_id')
    educator = Educator.query.filter_by(user_id=educator_id).first()
    exam = Exam.query.get(educator.exam_id) if educator else None

    mock_tests = MockTest.query.filter_by(educator_id=educator_id).all()
    return render_template('educator/manage_mock_tests.html', mock_tests=mock_tests, exam=exam)

@educator_bp.route('/upload_mock_test_questions', methods=['POST'])
def upload_mock_test_questions():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    if 'questions_file' not in request.files:
        flash('No file part', 'error')
        return redirect(url_for('educator.manage_mock_tests'))

    file = request.files['questions_file']
    if file.filename == '':
        flash('No selected file', 'error')
        return redirect(url_for('educator.manage_mock_tests'))

    if file and allowed_file(file.filename):
        questions = []
        csv_file = csv.DictReader(file.read().decode('utf-8').splitlines())
        for row in csv_file:
            questions.append(row)

        test_id = request.form['test_id']
        mock_test = MockTest.query.get(test_id)
        mock_test.upload_questions(questions)

        flash('Questions uploaded successfully!', 'success')
    else:
        flash('Invalid file format!', 'error')

    return redirect(url_for('educator.manage_mock_tests'))

@educator_bp.route('/update_mock_test/<int:test_id>', methods=['GET', 'POST'])
def update_mock_test(test_id):
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    mock_test = MockTest.query.get_or_404(test_id)
    if request.method == 'POST':
        mock_test.title = request.form['title']
        mock_test.duration = int(request.form['duration'])
        mock_test.negative_marking = float(request.form['negative_marking'])
        db.session.commit()
        flash('Mock test updated successfully!', 'success')
        return redirect(url_for('educator.manage_mock_tests'))

    return render_template('educator/update_mock_test.html', mock_test=mock_test)

@educator_bp.route('/track_student_progress')
def track_student_progress():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    # Fetch all mock test responses
    mock_test_responses = MockTestResponse.query.all()

    # Insert data into StudentProgress if not already present
    for response in mock_test_responses:
        existing_progress = StudentProgress.query.filter_by(student_id=response.student_id, mock_test_id=response.test_id).first()
        if not existing_progress:
            new_progress = StudentProgress(
                student_id=response.student_id,
                mock_test_id=response.test_id,
                score=response.score,
                study_hours=0,  # Default value, can be updated later
                feedback='',  # Default value, can be updated later
                date=response.timestamp
            )
            db.session.add(new_progress)
            db.session.commit()

    # Fetch all student progress data
    progress = StudentProgress.query.all()
    return render_template('educator/track_student_progress.html', progress=progress)

@educator_bp.route('/review_feedback')
def review_feedback():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    feedbacks = Feedback.query.all()
    return render_template('educator/review_feedback.html', feedbacks=feedbacks)

@educator_bp.route('/mock_test_dashboard')
def mock_test_dashboard():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    return render_template('educator/mock_test_dashboard.html')

@educator_bp.route('/create_mock_test', methods=['GET', 'POST'])
def create_mock_test():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    if request.method == 'POST':
        title = request.form['title']
        exam_id = request.form['exam_id']
        duration = int(request.form['duration'])
        negative_marking = float(request.form['negative_marking'])
        educator_id = session.get('user_id')

        new_mock_test = MockTest(
            title=title,
            exam_id=exam_id,
            duration=duration,
            negative_marking=negative_marking,
            educator_id=educator_id
        )
        db.session.add(new_mock_test)
        db.session.commit()
        flash('Mock test created successfully!', 'success')
        return redirect(url_for('educator.create_mock_test'))

    educator_id = session.get('user_id')
    educator = Educator.query.filter_by(user_id=educator_id).first()
    exam = Exam.query.get(educator.exam_id) if educator else None

    return render_template('educator/create_mock_test.html', exam=exam)

@educator_bp.route('/view_mock_tests')
def view_mock_tests():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    educator_id = session.get('user_id')
    mock_tests = MockTest.query.filter_by(educator_id=educator_id).all()
    return render_template('educator/view_mock_tests.html', mock_tests=mock_tests)

@educator_bp.route('/add_mock_test_question', methods=['GET', 'POST'])
def add_mock_test_question():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    if request.method == 'POST':
        test_id = request.form['test_id']
        question_texts = request.form.getlist('question_text[]')
        options_a = request.form.getlist('option_a[]')
        options_b = request.form.getlist('option_b[]')
        options_c = request.form.getlist('option_c[]')
        options_d = request.form.getlist('option_d[]')
        correct_answers = request.form.getlist('correct_answer[]')

        for i in range(len(question_texts)):
            new_question = MockTestQuestion(
                test_id=test_id,
                question_text=question_texts[i],
                option_a=options_a[i],
                option_b=options_b[i],
                option_c=options_c[i],
                option_d=options_d[i],
                correct_answer=correct_answers[i]
            )
            db.session.add(new_question)
        db.session.commit()

        flash('Questions added successfully!', 'success')
        return redirect(url_for('educator.add_mock_test_question'))

    educator_id = session.get('user_id')
    mock_tests = MockTest.query.filter_by(educator_id=educator_id).all()
    return render_template('educator/create_mock_test_question.html', mock_tests=mock_tests)

@educator_bp.route('/view_feedback')
def view_feedback():
    if 'user_id' not in session:
        flash('User not logged in!', 'error')
        return redirect(url_for('educator.login'))
    educator_id = session.get('user_id')
    educator = Educator.query.filter_by(user_id=educator_id).first()
    print(educator)
    if educator:
        feedbacks = Feedback.query.join(MockTest).filter(MockTest.exam_id == educator.exam_id).all()
        return render_template('educator/view_feedback.html', feedbacks=feedbacks)
    else:
        flash('Educator profile not found!', 'error')
        return redirect(url_for('educator.dashboard'))

@educator_bp.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('educator.login'))
