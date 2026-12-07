from flask import Flask, send_from_directory
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_mail import Mail, Message  # Add this line
from flask import Flask, request, render_template, flash, redirect, url_for, session

from models.educator import db
from routes.educator_routes import educator_bp
from routes.student_routes import student_bp
from routes.admin_routes import admin_bp


from models.user import * 
from models.educator import * 
from models.student import  * 
from models.exam import * 
from models.admin import *

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'yoursecfwwretwefwfwefwefhere'  # Add this line

# Email configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'xyz@gmail.com'
app.config['MAIL_PASSWORD'] = 'leyd rbij nwzh lbyl'
app.config['MAIL_DEFAULT_SENDER'] = 'Exam Navigator <xyz@gmail.com>'

# Initialize extensions
db.init_app(app)
migrate = Migrate(app, db)  # Add this line
mail = Mail(app)  # Add this line

# Register blueprints
app.register_blueprint(educator_bp, url_prefix='/educator')
app.register_blueprint(student_bp, url_prefix='/student')
app.register_blueprint(admin_bp, url_prefix='/admin')
# ...rest of your routes...

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'student_login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/login_page')
def login_page():
    return render_template('login_page.html')

@app.route('/student_signup')
def student_signup():
    return render_template('student_signup.html')

@app.route('/student_login')
def student_login():
    return render_template('student_login.html')

@app.route('/educator_signup_page')
def educator_signup_page():                     
    return render_template('educator_signup_page.html')

@app.route('/educator_login')
def educator_login():
    return render_template('educator_login.html')



@app.route('/educator_login')
def admin_login():
    return render_template('admin_login.html')
    
@app.route('/material_type')
def material_type():
    return render_template('material_type.html')

@app.route('/menu')
def menu():
    return render_template('menu.html')

@app.route('/level')
def level():
    return render_template('level.html')

@app.route('/upload_materials_page')
def upload_materials_page():
    return render_template('upload_materials_page.html')

@app.route('/404')
def not_found():
    return render_template('404.html')

if __name__ == '__main__':
    app.debug = True
    app.run(host='0.0.0.0', port=5001)
