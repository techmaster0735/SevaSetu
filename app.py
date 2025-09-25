from flask import Flask, request, jsonify, session, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_mail import Mail, Message
from flask_cors import CORS
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import os
import uuid
import jwt
from functools import wraps
import re
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configuration from environment variables
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'sevasetu-secret-key-2024')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 
    f"mysql+pymysql://{os.getenv('DB_USER', 'root')}:{os.getenv('DB_PASSWORD', 'password')}@{os.getenv('DB_HOST', 'localhost')}/{os.getenv('DB_NAME', 'sevasetu_db')}")
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))

# Email configuration
app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')

# Initialize extensions
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
mail = Mail(app)
CORS(app)

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'profiles'), exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'projects'), exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'documents'), exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Database Models
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    user_type = db.Column(db.Enum('volunteer', 'ngo', 'admin'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    volunteer_profile = db.relationship('Volunteer', backref='user', uselist=False, cascade='all, delete-orphan')
    ngo_profile = db.relationship('NGO', backref='user', uselist=False, cascade='all, delete-orphan')

class Volunteer(db.Model):
    __tablename__ = 'volunteers'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    date_of_birth = db.Column(db.Date)
    address = db.Column(db.Text)
    skills = db.Column(db.Text)  # JSON string of skills
    interests = db.Column(db.Text)  # JSON string of interests
    availability = db.Column(db.Text)  # JSON string of availability
    profile_picture = db.Column(db.String(255))
    bio = db.Column(db.Text)
    total_hours = db.Column(db.Integer, default=0)
    points = db.Column(db.Integer, default=0)
    badge_level = db.Column(db.Enum('bronze', 'silver', 'gold'), default='bronze')
    
    # Relationships
    task_assignments = db.relationship('TaskAssignment', backref='volunteer', cascade='all, delete-orphan')

class NGO(db.Model):
    __tablename__ = 'ngos'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    organization_name = db.Column(db.String(200), nullable=False)
    registration_number = db.Column(db.String(100))
    contact_person = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    website = db.Column(db.String(255))
    description = db.Column(db.Text)
    focus_areas = db.Column(db.Text)  # JSON string of focus areas
    logo = db.Column(db.String(255))
    documents = db.Column(db.Text)  # JSON string of document paths
    is_approved = db.Column(db.Boolean, default=False)
    approval_date = db.Column(db.DateTime)
    
    # Relationships
    projects = db.relationship('Project', backref='ngo', cascade='all, delete-orphan')

class Project(db.Model):
    __tablename__ = 'projects'
    
    id = db.Column(db.Integer, primary_key=True)
    ngo_id = db.Column(db.Integer, db.ForeignKey('ngos.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100))
    location = db.Column(db.String(200))
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    volunteers_needed = db.Column(db.Integer, default=1)
    volunteers_registered = db.Column(db.Integer, default=0)
    status = db.Column(db.Enum('draft', 'active', 'completed', 'cancelled'), default='draft')
    requirements = db.Column(db.Text)
    images = db.Column(db.Text)  # JSON string of image paths
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_approved = db.Column(db.Boolean, default=False)
    
    # Relationships
    tasks = db.relationship('Task', backref='project', cascade='all, delete-orphan')

class Task(db.Model):
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    estimated_hours = db.Column(db.Integer, default=1)
    deadline = db.Column(db.DateTime)
    priority = db.Column(db.Enum('low', 'medium', 'high'), default='medium')
    status = db.Column(db.Enum('open', 'assigned', 'in_progress', 'completed'), default='open')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    assignments = db.relationship('TaskAssignment', backref='task', cascade='all, delete-orphan')

class TaskAssignment(db.Model):
    __tablename__ = 'task_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('volunteers.id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    hours_logged = db.Column(db.Integer, default=0)
    status = db.Column(db.Enum('assigned', 'in_progress', 'completed', 'cancelled'), default='assigned')
    feedback = db.Column(db.Text)
    rating = db.Column(db.Integer)  # 1-5 rating

class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)
    response = db.Column(db.Text)
    responded_at = db.Column(db.DateTime)

# Authentication decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
            
            if not current_user or not current_user.is_active:
                return jsonify({'message': 'Invalid token'}), 401
                
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Invalid token'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(current_user, *args, **kwargs):
        if current_user.user_type != 'admin':
            return jsonify({'message': 'Admin access required'}), 403
        return f(current_user, *args, **kwargs)
    return decorated

# Utility functions
def send_email(to, subject, template, **kwargs):
    try:
        msg = Message(
            subject=subject,
            recipients=[to],
            html=template.format(**kwargs)
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email sending failed: {str(e)}")
        return False

def generate_token(user_id):
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(days=7)
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

# API Routes

# Authentication Routes
@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'user_type']
        for field in required_fields:
            if field not in data:
                return jsonify({'message': f'{field} is required'}), 400
        
        # Validate email format
        if not validate_email(data['email']):
            return jsonify({'message': 'Invalid email format'}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'message': 'Email already registered'}), 400
        
        # Validate user type
        if data['user_type'] not in ['volunteer', 'ngo']:
            return jsonify({'message': 'Invalid user type'}), 400
        
        # Create user
        password_hash = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        user = User(
            email=data['email'],
            password_hash=password_hash,
            user_type=data['user_type']
        )
        
        db.session.add(user)
        db.session.commit()
        
        # Create profile based on user type
        if data['user_type'] == 'volunteer':
            profile = Volunteer(
                user_id=user.id,
                full_name=data.get('full_name', ''),
                phone=data.get('phone', ''),
                skills=data.get('skills', '[]'),
                interests=data.get('interests', '[]')
            )
        else:  # ngo
            profile = NGO(
                user_id=user.id,
                organization_name=data.get('organization_name', ''),
                contact_person=data.get('contact_person', ''),
                phone=data.get('phone', ''),
                description=data.get('description', ''),
                focus_areas=data.get('focus_areas', '[]')
            )
        
        db.session.add(profile)
        db.session.commit()
        
        # Send welcome email
        email_template = """
        <h2>Welcome to SevaSetu!</h2>
        <p>Dear {name},</p>
        <p>Thank you for joining SevaSetu as a {user_type}. Your account has been created successfully.</p>
        <p>You can now log in and start making a difference in your community.</p>
        <p>Best regards,<br>The SevaSetu Team</p>
        """
        
        send_email(
            user.email,
            'Welcome to SevaSetu',
            email_template,
            name=data.get('full_name', data.get('organization_name', 'User')),
            user_type=data['user_type'].title()
        )
        
        return jsonify({
            'message': 'Registration successful',
            'user_id': user.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Registration failed: {str(e)}'}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'message': 'Email and password are required'}), 400
        
        user = User.query.filter_by(email=data['email']).first()
        
        if not user or not bcrypt.check_password_hash(user.password_hash, data['password']):
            return jsonify({'message': 'Invalid credentials'}), 401
        
        if not user.is_active:
            return jsonify({'message': 'Account is deactivated'}), 401
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Generate token
        token = generate_token(user.id)
        
        # Get profile data
        profile_data = {}
        if user.user_type == 'volunteer' and user.volunteer_profile:
            profile_data = {
                'full_name': user.volunteer_profile.full_name,
                'points': user.volunteer_profile.points,
                'badge_level': user.volunteer_profile.badge_level
            }
        elif user.user_type == 'ngo' and user.ngo_profile:
            profile_data = {
                'organization_name': user.ngo_profile.organization_name,
                'is_approved': user.ngo_profile.is_approved
            }
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user.id,
                'email': user.email,
                'user_type': user.user_type,
                'profile': profile_data
            }
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'Login failed: {str(e)}'}), 500

@app.route('/api/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    try:
        profile_data = {
            'id': current_user.id,
            'email': current_user.email,
            'user_type': current_user.user_type,
            'created_at': current_user.created_at.isoformat(),
            'last_login': current_user.last_login.isoformat() if current_user.last_login else None
        }
        
        if current_user.user_type == 'volunteer' and current_user.volunteer_profile:
            vol = current_user.volunteer_profile
            profile_data.update({
                'full_name': vol.full_name,
                'phone': vol.phone,
                'bio': vol.bio,
                'skills': vol.skills,
                'interests': vol.interests,
                'total_hours': vol.total_hours,
                'points': vol.points,
                'badge_level': vol.badge_level,
                'profile_picture': vol.profile_picture
            })
        elif current_user.user_type == 'ngo' and current_user.ngo_profile:
            ngo = current_user.ngo_profile
            profile_data.update({
                'organization_name': ngo.organization_name,
                'contact_person': ngo.contact_person,
                'phone': ngo.phone,
                'description': ngo.description,
                'focus_areas': ngo.focus_areas,
                'is_approved': ngo.is_approved,
                'logo': ngo.logo
            })
        
        return jsonify(profile_data), 200
        
    except Exception as e:
        return jsonify({'message': f'Failed to get profile: {str(e)}'}), 500

# File upload routes
@app.route('/api/upload', methods=['POST'])
@token_required
def upload_file(current_user):
    try:
        if 'file' not in request.files:
            return jsonify({'message': 'No file provided'}), 400
        
        file = request.files['file']
        file_type = request.form.get('type', 'general')  # profile, project, document
        
        if file.filename == '':
            return jsonify({'message': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'message': 'File type not allowed'}), 400
        
        # Generate unique filename
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        
        # Determine upload path based on file type
        if file_type == 'profile':
            upload_path = os.path.join(app.config['UPLOAD_FOLDER'], 'profiles', unique_filename)
        elif file_type == 'project':
            upload_path = os.path.join(app.config['UPLOAD_FOLDER'], 'projects', unique_filename)
        else:
            upload_path = os.path.join(app.config['UPLOAD_FOLDER'], 'documents', unique_filename)
        
        file.save(upload_path)
        
        # Return relative path for database storage
        relative_path = os.path.join(file_type + 's', unique_filename).replace('\\', '/')
        
        return jsonify({
            'message': 'File uploaded successfully',
            'filename': unique_filename,
            'path': relative_path
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'Upload failed: {str(e)}'}), 500

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Contact message route
@app.route('/api/contact', methods=['POST'])
def contact():
    try:
        data = request.get_json()
        
        required_fields = ['name', 'email', 'message']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'message': f'{field} is required'}), 400
        
        if not validate_email(data['email']):
            return jsonify({'message': 'Invalid email format'}), 400
        
        # Save contact message
        message = ContactMessage(
            name=data['name'],
            email=data['email'],
            message=data['message']
        )
        
        db.session.add(message)
        db.session.commit()
        
        # Send confirmation email
        email_template = """
        <h2>Thank you for contacting SevaSetu</h2>
        <p>Dear {name},</p>
        <p>We have received your message and will get back to you within 24-48 hours.</p>
        <p>Your message: {message}</p>
        <p>Best regards,<br>The SevaSetu Team</p>
        """
        
        send_email(
            data['email'],
            'Message Received - SevaSetu',
            email_template,
            name=data['name'],
            message=data['message']
        )
        
        return jsonify({'message': 'Message sent successfully'}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to send message: {str(e)}'}), 500

# Project routes
@app.route('/api/projects', methods=['GET'])
def get_projects():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        category = request.args.get('category')
        status = request.args.get('status', 'active')
        
        query = Project.query.filter_by(is_approved=True)
        
        if category:
            query = query.filter_by(category=category)
        
        if status:
            query = query.filter_by(status=status)
        
        projects = query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        project_list = []
        for project in projects.items:
            project_data = {
                'id': project.id,
                'title': project.title,
                'description': project.description,
                'category': project.category,
                'location': project.location,
                'start_date': project.start_date.isoformat() if project.start_date else None,
                'end_date': project.end_date.isoformat() if project.end_date else None,
                'volunteers_needed': project.volunteers_needed,
                'volunteers_registered': project.volunteers_registered,
                'status': project.status,
                'ngo_name': project.ngo.organization_name,
                'created_at': project.created_at.isoformat()
            }
            project_list.append(project_data)
        
        return jsonify({
            'projects': project_list,
            'total': projects.total,
            'pages': projects.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'Failed to get projects: {str(e)}'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create admin user if it doesn't exist
        admin_user = User.query.filter_by(email='admin@sevasetu.com').first()
        if not admin_user:
            admin_user = User(
                email='admin@sevasetu.com',
                password_hash=bcrypt.generate_password_hash('admin123').decode('utf-8'),
                user_type='admin',
                is_verified=True
            )
            db.session.add(admin_user)
            db.session.commit()
            print("Admin user created: admin@sevasetu.com / admin123")
    
    app.run(debug=True, host='0.0.0.0', port=5000)