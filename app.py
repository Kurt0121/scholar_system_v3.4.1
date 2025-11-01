from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_from_directory, abort, render_template
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime, timedelta, timezone
import uuid
from PIL import Image
import qrcode
import cv2
import numpy as np
import io
import base64

# Try to import pyzbar for QR code scanning
try:
    from pyzbar.pyzbar import decode
    QR_AVAILABLE = True
except ImportError:
    print("Warning: pyzbar not available. QR code scanning will be disabled.")
    QR_AVAILABLE = False
    decode = None
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import random
import string

from config import Config
from models import db, User, Batch, Application, Document, Payout, Announcement, Message, MessageAttachment, ChatMessage, ChatAttachment, ActivityLog, Parent, Sibling, Grades, SupportTicket, SupportMessage
from forms import RegistrationForm, LoginForm, ApplicationForm, ParentForm, SiblingForm, AnnouncementForm, GradesForm
from support_bot import bot as support_bot

app = Flask(__name__, static_folder='static', static_url_path='/static')
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["1000 per day", "200 per hour"]
)

# Initialize caching (optimized for PythonAnywhere)
cache = Cache(app, config={
    'CACHE_TYPE': 'SimpleCache',  # Use simple cache (no Redis needed for free tier)
    'CACHE_DEFAULT_TIMEOUT': 300
})

# Login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'error'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Email configuration (you'll need to set these environment variables)
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
SMTP_USERNAME = os.getenv('SMTP_USERNAME', 'shecares001@gmail.com')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', 'zqkp muhb svmi qkby')

def send_reset_email(email, otp_code):
    """Send password reset OTP via email"""
    try:
        # Simple email sending using Python's smtplib (like PHP's mail function)
        import smtplib
        from email.mime.text import MIMEText

        # Configure your email settings here
        SMTP_SERVER = "smtp.gmail.com"  # or your email provider's SMTP
        SMTP_PORT = 587
        SMTP_USERNAME = "shecares001@gmail.com"  # Replace with your email
        SMTP_PASSWORD = "zqkp muhb svmi qkby"    # Replace with your Gmail app password

        # Create message
        subject = "Password Reset - Scholar ng Bayan"
        body = f"""Password Reset Request

You requested a password reset for your Scholar ng Bayan account.

Your OTP code is: {otp_code}

This code will expire in 15 minutes.

If you didn't request this reset, please ignore this email.

Best regards,
Scholar ng Bayan Team"""

        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = SMTP_USERNAME
        msg['To'] = email

        # Send email
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        server.sendmail(SMTP_USERNAME, email, msg.as_string())
        server.quit()

        print(f"OTP email sent successfully to {email}")
        return True

    except Exception as e:
        print(f"Email sending failed: {e}")
        # For testing: print OTP to console if email fails
        print(f"\n=== PASSWORD RESET OTP (Email failed, showing here) ===")
        print(f"Email: {email}")
        print(f"OTP Code: {otp_code}")
        print(f"Expires in: 15 minutes")
        print("=" * 50)
        return True

def generate_otp():
    """Generate a 6-digit OTP"""
    return ''.join(random.choices(string.digits, k=6))

# Create upload directories
def create_upload_dirs():
    directories = [
        app.config['UPLOAD_FOLDER'],
        os.path.join(app.config['UPLOAD_FOLDER'], app.config['PROFILE_PIC_FOLDER']),
        os.path.join(app.config['UPLOAD_FOLDER'], app.config['DOCUMENT_FOLDER']),
        os.path.join(app.config['UPLOAD_FOLDER'], app.config['ATTACHMENT_FOLDER'])
    ]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

# Utility functions
def save_profile_picture(file):
    if file and file.filename:
        # Generate unique filename
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], app.config['PROFILE_PIC_FOLDER'], unique_filename)
        
        try:
            # Resize and save image
            image = Image.open(file)
            image.thumbnail((500, 500))
            
            # Convert to RGB if necessary
            if image.mode in ('RGBA', 'LA'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                background.paste(image, mask=image.split()[-1])
                image = background
            
            image.save(filepath, 'JPEG', quality=85)
            return unique_filename
        except Exception as e:
            print(f"Error processing profile picture: {e}")
            return 'default_profile.png'
    return 'default_profile.png'

def save_document(file, folder):
    if file and file.filename:
        try:
            # Check file size (5MB limit)
            file.seek(0, os.SEEK_END)
            size = file.tell()
            file.seek(0)
            max_size = 5 * 1024 * 1024  # 5MB
            
            if size > max_size:
                raise ValueError(f'File size exceeds {max_size/1024/1024}MB limit')
            
            # Check file type
            allowed_types = ['application/pdf', 'image/jpeg', 'image/jpg', 'image/png']
            if not file.content_type in allowed_types:
                raise ValueError('Invalid file type. Allowed types: PDF, JPG, PNG')
            
            # Generate unique filename
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], folder, unique_filename)
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            file.save(filepath)
            return unique_filename, filename
            
        except Exception as e:
            print(f"Error saving document: {str(e)}")
            return None, None
    return None, None

@app.template_filter('ph_time')
def ph_time_filter(dt):
    """Convert UTC datetime to Philippine Time (UTC+8)"""
    if dt is None:
        return 'N/A'
    
    # If datetime is naive (no timezone), assume it's UTC
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    
    # Convert to Philippine time (UTC+8)
    ph_tz = timezone(timedelta(hours=8))
    ph_time = dt.astimezone(ph_tz)
    
    return ph_time.strftime('%B %d, %Y at %I:%M %p')

def log_activity(action, ip_address=None, user_agent=None):
    if current_user.is_authenticated:
        activity = ActivityLog(
            user_id=current_user.id,
            action=action,
            ip_address=ip_address or request.remote_addr,
            user_agent=user_agent or request.headers.get('User-Agent')
        )
        db.session.add(activity)
        db.session.commit()

def generate_qr_code(data):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    # Save QR code to attachments folder for message attachment
    filename = f"qr_{uuid.uuid4()}.png"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], app.config['ATTACHMENT_FOLDER'], filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    img.save(filepath)

    return filename

# QR Code decoding function
def decode_qr_code(image_data):
    """Decode QR code from image data"""
    if not QR_AVAILABLE:
        return None

    try:
        # Convert PIL Image to numpy array
        if isinstance(image_data, Image.Image):
            image = np.array(image_data)
        else:
            # Assume it's already a numpy array
            image = image_data

        # Convert to grayscale if needed
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

        # Decode QR codes
        decoded_objects = decode(image)

        if decoded_objects:
            # Return the first decoded QR code data
            return decoded_objects[0].data.decode('utf-8')
        else:
            return None

    except Exception as e:
        print(f"Error decoding QR code: {e}")
        return None

@app.route('/download_chat_attachment/<int:attachment_id>')
@login_required
def download_chat_attachment(attachment_id):
    """Download chat attachment"""
    try:
        # Find the attachment
        attachment = ChatAttachment.query.get_or_404(attachment_id)
        
        # Check if user has permission to access this attachment
        # (user should be in the same batch as the message)
        if attachment.message and attachment.message.batch:
            user_batch = current_user.batch
            if user_batch and user_batch.id == attachment.message.batch.id:
                # Serve the file
                return send_from_directory(
                    os.path.join(app.root_path, 'static', 'uploads', 'chat_attachments'),
                    attachment.filename,
                    as_attachment=True,
                    download_name=attachment.original_filename
                )
        
        flash('Access denied or attachment not found.', 'error')
        return redirect(url_for('group_chat', batch_id=current_user.batch_id))
        
    except Exception as e:
        flash('Error downloading file.', 'error')
        return redirect(url_for('group_chat', batch_id=current_user.batch_id))

# Routes
@app.route('/')
def index():
    announcements = Announcement.query.filter_by(is_pinned=True).order_by(Announcement.created_at.desc()).limit(3).all()
    if not announcements:
        announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(3).all()
    return render_template('index.html', announcements=announcements)

# Temporary debug route - add this to app.py
@app.route('/debug_users')
@login_required
def debug_users():
    users = User.query.filter(User.id != current_user.id, User.is_active == True).all()
    debug_info = {
        'current_user': current_user.id,
        'total_users': User.query.count(),
        'available_recipients': len(users),
        'users_list': [{'id': u.id, 'username': u.username, 'name': u.get_full_name()} for u in users]
    }
    return jsonify(debug_info)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = bool(request.form.get('remember'))
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password) and user.is_active:
            login_user(user, remember=remember)
            user.last_login = datetime.now(timezone.utc)
            db.session.commit()
            log_activity('User logged in')
            flash('Login successful!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegistrationForm()
    
    if request.method == 'GET':
        return render_template('register.html', form=form)
    
    if not form.validate_on_submit():
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{field}: {error}", 'error')
        return render_template('register.html', form=form)
    
    if form.validate_on_submit():
        # Check if username already exists
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash('Username already exists. Please choose a different username.', 'error')
            return render_template('register.html', form=form)
        
        # Check if email already exists
        existing_email = User.query.filter_by(email=form.email.data).first()
        if existing_email:
            flash('Email already registered. Please use a different email.', 'error')
            form.email.data = ''
            return render_template('register.html', form=form)
        
        # Get sibling data from form
        sibling_first_names = request.form.getlist('sibling_first_name[]')
        sibling_middle_names = request.form.getlist('sibling_middle_name[]')
        sibling_last_names = request.form.getlist('sibling_last_name[]')
        sibling_ages = request.form.getlist('sibling_age[]')
        sibling_schools = request.form.getlist('sibling_school[]')
        sibling_grade_years = request.form.getlist('sibling_grade_year[]')
        sibling_occupations = request.form.getlist('sibling_occupation[]')
        
        # Handle profile picture
        if 'profile_pic' in request.files:
            profile_pic = request.files['profile_pic']
            if profile_pic and profile_pic.filename:
                profile_pic_filename = save_profile_picture(profile_pic)
            else:
                profile_pic_filename = 'default_profile.png'
        else:
            profile_pic_filename = 'default_profile.png'

        # Create new user
        user = User(
            username=form.username.data,
            first_name=form.first_name.data,
            name_extension=form.name_extension.data,
            last_name=form.last_name.data,
            birthdate=form.birthdate.data,
            gender=form.gender.data,
            civil_status=form.civil_status.data,
            contact_number=form.contact_number.data,
            house_number=form.house_number.data,
            street=form.street.data,
            barangay=form.barangay.data,
            municipality=form.municipality.data,
            province=form.province.data,
            email=form.email.data,
            profile_pic=profile_pic_filename,
            role='user',
            
            # Father's information
            father_first_name=form.father_first_name.data,
            father_last_name=form.father_last_name.data,
            father_middle_name=form.father_middle_name.data,
            father_occupation=form.father_occupation.data,
            father_contact=form.father_contact.data,
            
            # Mother's information
            mother_first_name=form.mother_first_name.data,
            mother_last_name=form.mother_last_name.data,
            mother_middle_name=form.mother_middle_name.data,
            mother_occupation=form.mother_occupation.data,
            mother_contact=form.mother_contact.data,
            
            # Guardian's information (optional)
            guardian_first_name=form.guardian_first_name.data,
            guardian_last_name=form.guardian_last_name.data,
            guardian_middle_name=form.guardian_middle_name.data,
            guardian_occupation=form.guardian_occupation.data,
            guardian_contact=form.guardian_contact.data,
            guardian_relationship=form.guardian_relationship.data
        )
        
        # Set the password and save
        user.set_password(form.password.data)
        db.session.add(user)
        
        # Create sibling records
        total_siblings = len(sibling_first_names)
        for i in range(total_siblings):
            if sibling_first_names[i] and sibling_last_names[i]:
                sibling = Sibling(
                    first_name=sibling_first_names[i],
                    middle_name=(sibling_middle_names[i] if i < len(sibling_middle_names) and sibling_middle_names[i] else None),
                    last_name=sibling_last_names[i],
                    age=(int(sibling_ages[i]) if i < len(sibling_ages) and sibling_ages[i] else None),
                    school=(sibling_schools[i] if i < len(sibling_schools) and sibling_schools[i] else None),
                    grade_or_year_level=(sibling_grade_years[i] if i < len(sibling_grade_years) and sibling_grade_years[i] else None),
                    occupation=(sibling_occupations[i] if i < len(sibling_occupations) and sibling_occupations[i] else None),
                    user=user
                )
                db.session.add(sibling)
        
        try:
            db.session.commit()
            log_activity('New user registered')
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
            return render_template('register.html', form=form)
        
@app.route('/dashboard')
@login_required
def dashboard():
    # Redirect admins and super admins to admin dashboard
    if current_user.role in ['admin', 'super_admin']:
        return redirect(url_for('admin_dashboard'))
    
    announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(5).all()
    recent_applications = Application.query.filter_by(user_id=current_user.id).order_by(Application.created_at.desc()).limit(5).all()
    return render_template('dashboard.html', 
                         announcements=announcements, 
                         recent_applications=recent_applications)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        # Username is not editable for security reasons
        current_user.email = request.form.get('email')
        current_user.first_name = request.form.get('first_name')
        current_user.middle_name = request.form.get('middle_name')
        current_user.name_extension = request.form.get('name_extension')
        current_user.last_name = request.form.get('last_name')
        current_user.contact_number = request.form.get('contact_number')
        # Update location fields
        current_user.house_number = request.form.get('house_number')
        current_user.street = request.form.get('street')
        current_user.barangay = request.form.get('barangay')
        current_user.municipality = request.form.get('municipality')
        current_user.province = request.form.get('province')
        
        birthdate_str = request.form.get('birthdate')
        if birthdate_str:
            try:
                current_user.birthdate = datetime.strptime(birthdate_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid birthdate format!', 'error')
                return redirect(url_for('profile'))
        
        profile_pic = request.files.get('profile_pic')
        if profile_pic and profile_pic.filename:
            profile_pic_filename = save_profile_picture(profile_pic)
            current_user.profile_pic = profile_pic_filename
        
        db.session.commit()
        log_activity('Profile updated')
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    # Get user's payout history
    payouts = []
    if current_user.role == 'user':
        application = Application.query.filter_by(user_id=current_user.id).first()
        if application:
            payouts = Payout.query.filter_by(application_id=application.id)\
                .order_by(Payout.payout_date.desc())\
                .limit(10)\
                .all()
    
    return render_template('profile.html', payouts=payouts)


@app.route('/profile/change_password', methods=['POST'])
@login_required
def change_password():
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')

    if not current_password or not new_password or not confirm_password:
        flash('All password fields are required.', 'error')
        return redirect(url_for('profile'))

    if not current_user.check_password(current_password):
        flash('Current password is incorrect.', 'error')
        return redirect(url_for('profile'))

    if new_password != confirm_password:
        flash('New passwords do not match.', 'error')
        return redirect(url_for('profile'))

    if len(new_password) < 6:
        flash('New password must be at least 6 characters.', 'error')
        return redirect(url_for('profile'))

    current_user.set_password(new_password)
    db.session.commit()
    log_activity('Password changed from profile')
    flash('Password updated successfully.', 'success')
    return redirect(url_for('profile'))

@app.route('/tracker')
@login_required
def tracker():
    application = Application.query.filter_by(user_id=current_user.id).order_by(Application.created_at.desc()).first()

    if not application:
        return render_template('tracker.html', application=None, documents_status=None, progress_percentage=0)

    required_documents_list = [
        'Class Card / Certificate of Grades',
        'Certificate of Employment / COR',
        'Identification Card',
        'Letter of Intent',
        '2x2 ID Picture'
    ]

    # Create a dictionary for quick lookup of submitted documents by type
    submitted_documents_map = {doc.document_type: doc for doc in application.documents}
    
    documents_status = []
    approved_count = 0
    for doc_name in required_documents_list:
        doc_info = {'name': doc_name, 'status': 'Missing', 'approval_status': 'N/A', 'id': None}
        if doc_name in submitted_documents_map:
            doc = submitted_documents_map[doc_name]
            doc_info['status'] = 'Submitted'
            doc_info['approval_status'] = doc.approval_status
            doc_info['id'] = doc.id
            if doc.approval_status == 'approved':
                approved_count += 1
        documents_status.append(doc_info)

    total_count = len(required_documents_list)
    # Calculate progress based on approved documents
    progress_percentage = (approved_count / total_count) * 100 if total_count > 0 else 0
    
    # Calculate overall application progress
    timeline_steps = [
        {'name': 'Application Submitted', 'status': 'completed', 'date': application.created_at},
        {'name': 'Under Review', 'status': 'completed' if application.status in ['under_review', 'approved', 'rejected'] else 'pending', 'date': application.updated_at if application.status != 'pending' else None},
        {'name': 'Documents Approved', 'status': 'completed' if approved_count == total_count else 'in_progress' if approved_count > 0 else 'pending', 'date': None},
        {'name': 'Application Approved', 'status': 'completed' if application.status == 'approved' else 'rejected' if application.status == 'rejected' else 'pending', 'date': application.updated_at if application.status in ['approved', 'rejected'] else None},
    ]

    return render_template('tracker.html', 
                         application=application,
                         documents_status=documents_status,
                         progress_percentage=progress_percentage,
                         timeline_steps=timeline_steps)

@app.route('/announcements')
def announcements():
    page = request.args.get('page', 1, type=int)
    per_page = 10

    announcements_query = Announcement.query.order_by(
        Announcement.is_pinned.desc(),
        Announcement.created_at.desc()
    )

    announcements_list = announcements_query.paginate(
        page=page, per_page=per_page, error_out=False
    )

    # Get grades submitted by current user for each announcement (if logged in)
    user_grades = {}
    if current_user.is_authenticated:
        grades_list = Grades.query.filter_by(user_id=current_user.id).all()
        user_grades = {grade.announcement_id: grade for grade in grades_list}

    return render_template('announcements.html',
                         announcements=announcements_list.items,
                         pagination=announcements_list,
                         user_grades=user_grades)

@app.route('/create_announcement', methods=['GET', 'POST'])
@login_required
def create_announcement():
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('announcements'))

    # Check if we're editing an existing announcement
    # For GET requests, check query string; for POST, check form or query string
    announcement_id = request.args.get('edit', type=int)
    announcement = None
    
    if announcement_id:
        announcement = Announcement.query.get_or_404(announcement_id)
    
    form = AnnouncementForm()

    if request.method == 'GET':
        # Pre-populate form with existing data if editing
        if announcement:
            form.title.data = announcement.title
            form.content.data = announcement.content
            form.announcement_type.data = announcement.announcement_type
            # Convert string to datetime object if when field exists
            if announcement.when:
                try:
                    # Parse the datetime string to datetime object
                    form.when.data = datetime.strptime(announcement.when, '%Y-%m-%dT%H:%M')
                except (ValueError, TypeError):
                    # If parsing fails, leave it as None
                    form.when.data = None
            else:
                form.when.data = None
            form.where.data = announcement.where
            form.what.data = announcement.what
            form.is_pinned.data = announcement.is_pinned
        
        return render_template('create_announcement.html', form=form, announcement=announcement)

    # POST request handling
    if form.validate_on_submit():
        # Convert datetime to string if when field is provided
        when_str = form.when.data.strftime('%Y-%m-%dT%H:%M') if form.when.data else None
        
        if announcement:
            # Update existing announcement
            announcement.title = form.title.data
            announcement.content = form.content.data
            announcement.announcement_type = form.announcement_type.data
            announcement.when = when_str
            announcement.where = form.where.data
            announcement.what = form.what.data
            announcement.is_pinned = bool(form.is_pinned.data)
            announcement.updated_at = datetime.now(timezone.utc)
            
            log_activity(f'Announcement updated: {announcement.title}')
            flash('Announcement updated successfully!', 'success')
        else:
            # Create new announcement
            announcement = Announcement(
                title=form.title.data,
                content=form.content.data,
                announcement_type=form.announcement_type.data,
                when=when_str,
                where=form.where.data,
                what=form.what.data,
                is_pinned=bool(form.is_pinned.data),
                author_id=current_user.id
            )
            db.session.add(announcement)
            
            log_activity('Announcement created')
            flash('Announcement created successfully!', 'success')

        db.session.commit()
        return redirect(url_for('announcements'))
    else:
        # Flash validation errors
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{field}: {error}", 'error')

    return render_template('create_announcement.html', form=form, announcement=announcement)


@app.route('/delete_announcement/<int:announcement_id>', methods=['POST'])
@login_required
def delete_announcement(announcement_id):
    """Delete an announcement"""
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied.', 'error')
        return redirect(url_for('announcements'))
    
    announcement = Announcement.query.get_or_404(announcement_id)
    announcement_title = announcement.title
    
    try:
        # Delete related records first (if cascade doesn't work automatically)
        # Delete grades
        if announcement.grades:
            for grade in announcement.grades:
                db.session.delete(grade)
        
        # Delete payouts
        if announcement.payouts:
            for payout in announcement.payouts:
                db.session.delete(payout)
        
        # Delete the announcement
        db.session.delete(announcement)
        db.session.commit()
        log_activity(f'Announcement deleted: {announcement_title}')
        flash('Announcement deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        # Show the actual error for debugging
        print(f"Error deleting announcement: {str(e)}")
        flash(f'Error deleting announcement: {str(e)}', 'error')
    
    return redirect(url_for('announcements'))

@app.route('/edit_application/<int:application_id>', methods=['GET', 'POST'])
@login_required
def edit_application(application_id):
    # Find the application
    application = Application.query.get_or_404(application_id)

    # Check if user owns the application or is admin
    if application.user_id != current_user.id and current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))

    # Only allow editing if status is pending
    if application.status != 'pending':
        flash('You can only edit pending applications.', 'error')
        return redirect(url_for('application_details', application_id=application_id))

    if request.method == 'GET':
        # Pre-populate form with existing data
        return render_template('apply.html',
                             programs=app.config['SCHOLARSHIP_PROGRAMS'],
                             format_address=format_address,
                             edit_mode=True,
                             application=application)

    if request.method == 'POST':
        # Update application data
        application.program = request.form.get('program')
        application.school = request.form.get('school')
        application.school_address = request.form.get('school_address')
        application.school_type = request.form.get('school_type')
        application.course = request.form.get('course')
        application.year_level = request.form.get('year_level')
        application.gpa = float(request.form.get('gpa'))
        application.family_income = request.form.get('family_income')
        application.updated_at = datetime.now(timezone.utc)

        # Handle document uploads (only if new files are provided)
        documents = [
            ('class_card', 'Class Card / Certificate of Grades'),
            ('coe_cor', 'Certificate of Employment / COR'),
            ('id_card', 'Identification Card'),
            ('letter_of_intent', 'Letter of Intent'),
            ('id_picture', '2x2 ID Picture')
        ]

        for field, doc_type in documents:
            file = request.files.get(field)
            if file and file.filename:
                # Remove existing document of this type if exists
                existing_doc = Document.query.filter_by(
                    application_id=application.id,
                    document_type=doc_type
                ).first()
                if existing_doc:
                    # Optionally remove file from disk
                    try:
                        import os
                        file_path = os.path.join(app.config['UPLOAD_FOLDER'], app.config['DOCUMENT_FOLDER'], existing_doc.filename)
                        if os.path.exists(file_path):
                            os.remove(file_path)
                    except:
                        pass
                    db.session.delete(existing_doc)

                # Save new document
                filename, original_filename = save_document(file, app.config['DOCUMENT_FOLDER'])
                if filename:
                    document = Document(
                        document_type=doc_type,
                        filename=filename,
                        original_filename=original_filename,
                        application_id=application.id
                    )
                    db.session.add(document)

        db.session.commit()
        log_activity('Scholarship application updated')
        flash('Application updated successfully!', 'success')
        return redirect(url_for('application_details', application_id=application_id))

@app.route('/apply', methods=['GET', 'POST'])
@login_required
def apply():
    # Block admins and super admins from accessing application form
    if current_user.role in ['admin', 'super_admin']:
        flash('Admins cannot submit scholarship applications.', 'error')
        return redirect(url_for('admin_dashboard'))

    # ONE APPLICATION PER ACCOUNT - Check if user already has ANY application
    existing_application = Application.query.filter_by(user_id=current_user.id).first()

    if existing_application:
        flash('You have already submitted an application. Only one application is allowed per account.', 'warning')
        return redirect(url_for('tracker'))

    if request.method == 'POST':
        # Get form data
        program = request.form.get('program')
        school = request.form.get('school')
        course = request.form.get('course')
        year_level = request.form.get('year_level')
        gpa = request.form.get('gpa')
        parent_name = request.form.get('parent_name')
        parent_contact = request.form.get('parent_contact')
        family_income = request.form.get('family_income')
        
        # Validation
        errors = []
        if not program:
            errors.append('Program is required.')
        if not school:
            errors.append('School is required.')
        if not course:
            errors.append('Course is required.')
        if not year_level:
            errors.append('Year level is required.')
        if not gpa:
            errors.append('GPA is required.')
        elif float(gpa) < 1.0 or float(gpa) > 5.0:
            errors.append('GPA must be between 1.0 and 5.0.')
        if not parent_name:
            errors.append('Parent/Guardian name is required.')
        if not parent_contact:
            errors.append('Parent/Guardian contact is required.')
        if not family_income:
            errors.append('Family income is required.')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('apply.html')
        
        # Create application
        application = Application(
            program=program,
            school=school,
            school_address=request.form.get('school_address'),
            school_type=request.form.get('school_type'),
            course=course,
            year_level=year_level,
            gpa=float(gpa),
            family_income=family_income,
            user_id=current_user.id
        )
        
        db.session.add(application)
        db.session.flush()  # Get the application ID
        
        # Handle document uploads
        documents = [
            ('class_card', 'Class Card / Certificate of Grades'),
            ('coe_cor', 'Certificate of Employment / COR'),
            ('id_card', 'Identification Card'),
            ('letter_of_intent', 'Letter of Intent'),
            ('id_picture', '2x2 ID Picture')
        ]
        
        for field, doc_type in documents:
            file = request.files.get(field)
            if file and file.filename:
                filename, original_filename = save_document(file, app.config['DOCUMENT_FOLDER'])
                if filename:
                    document = Document(
                        document_type=doc_type,
                        filename=filename,
                        original_filename=original_filename,
                        application_id=application.id
                    )
                    db.session.add(document)
        
        db.session.commit()
        log_activity('Scholarship application submitted')
        flash('Application submitted successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('apply.html', programs=app.config['SCHOLARSHIP_PROGRAMS'], format_address=format_address)

@app.route('/application/<int:application_id>')
@login_required
def application_details(application_id):
    application = Application.query.get_or_404(application_id)

    # Check if user owns the application or is admin
    if application.user_id != current_user.id and current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))

    # Get all active batches for the dropdown (for admin status updates)
    batches = Batch.query.filter_by(is_active=True).order_by(Batch.name.asc()).all()

    return render_template('application_details.html', application=application, format_address=format_address, batches=batches)

@app.route('/admin/document/<int:document_id>/update_status', methods=['POST'])
@login_required
def update_document_status(document_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    document = Document.query.get_or_404(document_id)
    new_status = request.form.get('status')

    if new_status not in ['pending', 'approved', 'rejected']:
        return jsonify({'success': False, 'message': 'Invalid status!'})

    document.approval_status = new_status
    document.approved_by = current_user.id
    document.approved_at = datetime.now(timezone.utc)
    db.session.commit()

    log_activity(f'Document {document_id} status updated to {new_status}')
    return jsonify({'success': True, 'message': 'Document status updated!'})

@app.route('/messages')
@login_required
def messages():
    folder = request.args.get('folder', 'inbox')
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # Build query based on folder
    if folder == 'sent':
        messages_query = Message.query.filter_by(sender_id=current_user.id)
    elif folder == 'archived':
        messages_query = Message.query.filter_by(recipient_id=current_user.id, is_archived=True)
    else:  # inbox
        messages_query = Message.query.filter_by(recipient_id=current_user.id, is_archived=False)
    
    messages_list = messages_query.order_by(Message.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Counts for different folders
    unread_count = Message.query.filter_by(recipient_id=current_user.id, is_read=False, is_archived=False).count()
    archived_count = Message.query.filter_by(recipient_id=current_user.id, is_archived=True).count()
    sent_count = Message.query.filter_by(sender_id=current_user.id).count()
    
    all_users = User.query.filter(User.id != current_user.id, User.is_active == True).all()
    
    return render_template('messages.html',
                         messages=messages_list.items,
                         pagination=messages_list,
                         unread_count=unread_count,
                         archived_count=archived_count,
                         sent_count=sent_count,
                         all_users=all_users,
                         folder=folder,
                         now=datetime.now(timezone.utc))

@app.route('/send_message', methods=['GET', 'POST'])
@login_required
def send_message():
    if request.method == 'POST':
        recipient_id = request.form.get('recipient_id')
        subject = request.form.get('subject')
        content = request.form.get('content')
        
        if not recipient_id or not subject or not content:
            flash('All fields are required!', 'error')
            return redirect(url_for('send_message'))
        
        # Check if recipient exists
        recipient = User.query.get(recipient_id)
        if not recipient:
            flash('Recipient not found!', 'error')
            return redirect(url_for('send_message'))
        
        message = Message(
            sender_id=current_user.id,
            recipient_id=recipient_id,
            subject=subject,
            content=content
        )
        
        db.session.add(message)
        db.session.flush()  # Get message ID
        
        # Handle attachments
        attachments = request.files.getlist('attachments')
        for attachment in attachments:
            if attachment and attachment.filename:
                filename, original_filename = save_document(attachment, app.config['ATTACHMENT_FOLDER'])
                if filename:
                    message_attachment = MessageAttachment(
                        filename=filename,
                        original_filename=original_filename,
                        message_id=message.id
                    )
                    db.session.add(message_attachment)
        
        db.session.commit()
        log_activity('Message sent')
        flash('Message sent successfully!', 'success')
        return redirect(url_for('messages'))
    
    users = User.query.filter(User.id != current_user.id, User.is_active == True).all()
    batches = Batch.query.filter_by(is_active=True).all()
    return render_template('send_message.html', users=users, batches=batches)

@app.route('/view_message/<int:message_id>')
@login_required
def view_message(message_id):
    message = Message.query.get_or_404(message_id)
    
    # Check if user is sender or recipient
    if message.sender_id != current_user.id and message.recipient_id != current_user.id:
        flash('Access denied!', 'error')
        return redirect(url_for('messages'))
    
    # Mark as read if recipient
    if message.recipient_id == current_user.id and not message.is_read:
        message.is_read = True
        message.read_at = datetime.now(timezone.utc)
        db.session.commit()
    
    return render_template('view_message.html', message=message)
@app.route('/reply_message/<int:message_id>', methods=['POST'])
@login_required
def reply_message(message_id):
    original_message = Message.query.get_or_404(message_id)
    content = request.form.get('content')
    
    if not content:
        flash('Message content is required!', 'error')
        return redirect(url_for('view_message', message_id=message_id))
    
    # Create reply message
    reply = Message(
        sender_id=current_user.id,
        recipient_id=original_message.sender_id,
        subject=f"Re: {original_message.subject}",
        content=content
    )
    
    db.session.add(reply)
    db.session.commit()
    
    log_activity('Message reply sent')
    flash('Reply sent successfully!', 'success')
    return redirect(url_for('messages', folder='sent'))

# ADD THIS MISSING ROUTE - mark messages as read
@app.route('/api/mark_messages_read', methods=['POST'])
@login_required
def mark_messages_read():
    """Mark all messages as read for the current user"""
    try:
        # Mark all unread messages as read
        updated = Message.query.filter_by(
            recipient_id=current_user.id, 
            is_read=False
        ).update({'is_read': True, 'read_at': datetime.now(timezone.utc)})
        
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'Marked {updated} messages as read',
            'updated_count': updated
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False, 
            'message': f'Error: {str(e)}'
        }), 500

# ADD THIS ROUTE TOO - mark single message as read
@app.route('/api/mark_message_read/<int:message_id>', methods=['POST'])
@login_required
def mark_message_read(message_id):
    """Mark a single message as read"""
    try:
        message = Message.query.filter_by(
            id=message_id,
            recipient_id=current_user.id
        ).first()
        
        if message and not message.is_read:
            message.is_read = True
            message.read_at = datetime.now(timezone.utc)
            db.session.commit()
            
            return jsonify({
                'success': True, 
                'message': 'Message marked as read'
            })
        else:
            return jsonify({
                'success': False, 
                'message': 'Message not found or already read'
            }), 404
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False, 
            'message': f'Error: {str(e)}'
        }), 500


# ADD THESE MISSING ARCHIVE ROUTES

# ADD THESE COMPLETE ARCHIVE ROUTES

@app.route('/archive_message/<int:message_id>', methods=['POST'])
@login_required
def archive_message(message_id):
    """Archive a single message"""
    try:
        message = Message.query.filter_by(
            id=message_id,
            recipient_id=current_user.id
        ).first()
        
        if message:
            message.is_archived = True
            db.session.commit()
            flash('Message archived successfully!', 'success')
            log_activity(f'Archived message {message_id}')
        else:
            flash('Message not found!', 'error')
    
    except Exception as e:
        db.session.rollback()
        flash(f'Error archiving message: {str(e)}', 'error')
    
    return redirect(url_for('messages'))

@app.route('/unarchive_message/<int:message_id>', methods=['POST'])
@login_required
def unarchive_message(message_id):
    """Unarchive a single message"""
    try:
        message = Message.query.filter_by(
            id=message_id,
            recipient_id=current_user.id
        ).first()
        
        if message:
            message.is_archived = False
            db.session.commit()
            flash('Message restored from archive!', 'success')
            log_activity(f'Unarchived message {message_id}')
        else:
            flash('Message not found!', 'error')
    
    except Exception as e:
        db.session.rollback()
        flash(f'Error unarchiving message: {str(e)}', 'error')
    
    return redirect(url_for('messages', folder='archived'))

@app.route('/api/archive_messages', methods=['POST'])
@login_required
def archive_messages():
    """Archive multiple messages (AJAX)"""
    try:
        data = request.get_json()
        message_ids = data.get('message_ids', [])
        
        if not message_ids:
            return jsonify({
                'success': False, 
                'message': 'No messages selected'
            }), 400
        
        # Archive selected messages
        updated = Message.query.filter(
            Message.id.in_(message_ids),
            Message.recipient_id == current_user.id
        ).update({'is_archived': True}, synchronize_session=False)
        
        db.session.commit()
        log_activity(f'Archived {updated} messages')
        
        return jsonify({
            'success': True, 
            'message': f'Archived {updated} messages',
            'updated_count': updated
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False, 
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/unarchive_messages', methods=['POST'])
@login_required
def unarchive_messages():
    """Unarchive multiple messages (AJAX)"""
    try:
        data = request.get_json()
        message_ids = data.get('message_ids', [])
        
        if not message_ids:
            return jsonify({
                'success': False, 
                'message': 'No messages selected'
            }), 400
        
        # Unarchive selected messages
        updated = Message.query.filter(
            Message.id.in_(message_ids),
            Message.recipient_id == current_user.id
        ).update({'is_archived': False}, synchronize_session=False)
        
        db.session.commit()
        log_activity(f'Unarchived {updated} messages')
        
        return jsonify({
            'success': True, 
            'message': f'Restored {updated} messages from archive',
            'updated_count': updated
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False, 
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/delete_messages', methods=['POST'])
@login_required
def delete_messages():
    """Delete selected messages"""
    try:
        data = request.get_json()
        message_ids = data.get('message_ids', [])
        
        if not message_ids:
            return jsonify({
                'success': False, 
                'message': 'No messages selected'
            }), 400
        
        # Delete messages
        # Note: You might want to implement soft delete instead
        deleted = Message.query.filter(
            Message.id.in_(message_ids),
            Message.recipient_id == current_user.id
        ).delete(synchronize_session=False)
        
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'Deleted {deleted} messages',
            'deleted_count': deleted
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False, 
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/toggle_message_star/<int:message_id>', methods=['POST'])
@login_required
def toggle_message_star(message_id):
    """Toggle star status of a message"""
    try:
        message = Message.query.filter_by(
            id=message_id,
            recipient_id=current_user.id
        ).first()
        
        if message:
            # Toggle star status - you might need to add 'is_starred' field to Message model
            # For now, we'll just return success
            return jsonify({
                'success': True, 
                'message': 'Message starred status updated',
                'is_starred': True  # Placeholder
            })
        else:
            return jsonify({
                'success': False, 
                'message': 'Message not found'
            }), 404
    
    except Exception as e:
        return jsonify({
            'success': False, 
            'message': f'Error: {str(e)}'
        }), 500

# Continue with the rest of your routes...
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    # ... rest of your code
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))
    
    # Statistics
    stats = {
        'total_users': User.query.count(),
        'active_users': User.query.filter_by(is_active=True).count(),
        'pending_applications': Application.query.filter_by(status='pending').count(),
        'approved_applications': Application.query.filter_by(status='approved').count(),
        'rejected_applications': Application.query.filter_by(status='rejected').count(),
        'under_review_applications': Application.query.filter_by(status='under_review').count(),
        'total_batches': Batch.query.count(),
        'active_batches': Batch.query.filter_by(is_active=True).count(),
        'total_announcements': Announcement.query.count(),
        'total_messages': Message.query.count(),
        'today_applications': Application.query.filter(
            Application.created_at >= datetime.now(timezone.utc).date()
        ).count()
    }
    
    recent_activity = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(10).all()
    recent_applications = Application.query.order_by(Application.created_at.desc()).limit(5).all()
    
    return render_template('admin_dashboard.html',
                         stats=stats,
                         recent_activity=recent_activity,
                         recent_applications=recent_applications,
                         current_time=datetime.now(timezone.utc))

@app.route('/admin/applications')
@login_required
def manage_applications():
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))

    status = request.args.get('status', 'all')
    page = request.args.get('page', 1, type=int)
    per_page = 20

    if status == 'all':
        applications_query = Application.query
    else:
        applications_query = Application.query.filter_by(status=status)

    applications_list = applications_query.order_by(Application.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    # Get all active batches for the dropdown
    batches = Batch.query.filter_by(is_active=True).order_by(Batch.name.asc()).all()

    return render_template('manage_applications.html',
                         applications=applications_list.items,
                         pagination=applications_list,
                         status=status,
                         status_options=app.config['APPLICATION_STATUS'],
                         batches=batches)

@app.route('/admin/application/<int:application_id>/update', methods=['POST'])
@login_required
def update_application_status(application_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    application = Application.query.get_or_404(application_id)
    new_status = request.form.get('status')
    remarks = request.form.get('remarks')
    batch_id = request.form.get('batch_id', type=int)

    if new_status not in app.config['APPLICATION_STATUS']:
        return jsonify({'success': False, 'message': 'Invalid status!'})

    application.status = new_status

    # If approved, assign to selected batch
    if new_status == 'approved':
        if batch_id:
            batch = Batch.query.get(batch_id)
            if batch:
                application.batch_id = batch.id
                application.user.batch_id = batch.id
            else:
                return jsonify({'success': False, 'message': 'Selected batch not found!'})
        else:
            return jsonify({'success': False, 'message': 'Please select a batch for approved applications!'})

    db.session.commit()

    log_activity(f'Application {application_id} status updated to {new_status}')

    # If approved and batch assigned, return redirect URL to group chat
    if new_status == 'approved' and batch_id:
        return jsonify({
            'success': True,
            'message': 'Application approved and assigned to batch!',
            'redirect': url_for('group_chat', batch_id=batch_id)
        })

    return jsonify({'success': True, 'message': 'Application status updated!'})

def format_address(user):
    """Helper function to format user address"""
    parts = []
    if user.house_number:
        parts.append(user.house_number)
    if user.street:
        parts.append(user.street)
    if user.barangay:
        parts.append(user.barangay)
    if user.municipality:
        parts.append(user.municipality)
    if user.province:
        parts.append(user.province)
    return ', '.join(parts)

@app.route('/admin/users')
@login_required
def manage_users():
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))
    
    role = request.args.get('role', 'all')
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    if role == 'all':
        users_query = User.query
    else:
        users_query = User.query.filter_by(role=role)
    
    users_list = users_query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('manage_users.html', 
                         users=users_list.items,
                         pagination=users_list,
                         role=role,
                         format_address=format_address)

    
    
@app.route('/admin/user/<int:user_id>/details')
@login_required
def view_user_details(user_id):
    """View complete details of a user"""
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))

    user = User.query.get_or_404(user_id)
    batches = Batch.query.filter_by(is_active=True).order_by(Batch.name.asc()).all()
    return render_template('view_user_details.html', user=user, current_time=datetime.now(timezone.utc), format_address=format_address, batches=batches)

@app.route('/admin/user/<int:user_id>/update', methods=['POST'])
@login_required
def update_user_role(user_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    user = User.query.get_or_404(user_id)
    new_role = request.form.get('role')
    is_active_raw = request.form.get('is_active')
    is_active = str(is_active_raw).lower() in ['true', '1', 'on', 'yes']

    if new_role not in ['student', 'admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Invalid role!'})

    # Prevent editing super_admin roles
    if user.role == 'super_admin':
        return jsonify({'success': False, 'message': 'Cannot modify super admin roles!'})

    # ✅ FIX: Kapag ginagawang admin, AUTOMATIC na i-activate
    if new_role in ['admin', 'super_admin']:
        user.is_active = True  # ✅ FORCE ACTIVATE when making someone admin
    else:
        user.is_active = is_active

    user.role = new_role

    db.session.commit()

    log_activity(f'User {user.username} role updated to {new_role}')
    return jsonify({'success': True, 'message': 'User updated successfully!'})

@app.route('/admin/user/create', methods=['POST'])
@login_required
def create_user():
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    # Get form data
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    role = request.form.get('role', 'student')
    first_name = request.form.get('first_name')
    middle_name = request.form.get('middle_name')
    last_name = request.form.get('last_name')
    name_extension = request.form.get('name_extension')
    birthdate_str = request.form.get('birthdate')
    gender = request.form.get('gender')
    civil_status = request.form.get('civil_status')
    contact_number = request.form.get('contact_number')
    house_number = request.form.get('house_number')
    street = request.form.get('street')
    barangay = request.form.get('barangay')
    municipality = request.form.get('municipality')
    province = request.form.get('province')

    # Father's information
    father_first_name = request.form.get('father_first_name')
    father_middle_name = request.form.get('father_middle_name')
    father_last_name = request.form.get('father_last_name')
    father_occupation = request.form.get('father_occupation')
    father_contact = request.form.get('father_contact')

    # Mother's information
    mother_first_name = request.form.get('mother_first_name')
    mother_middle_name = request.form.get('mother_middle_name')
    mother_last_name = request.form.get('mother_last_name')
    mother_occupation = request.form.get('mother_occupation')
    mother_contact = request.form.get('mother_contact')

    # Guardian's information
    guardian_first_name = request.form.get('guardian_first_name')
    guardian_middle_name = request.form.get('guardian_middle_name')
    guardian_last_name = request.form.get('guardian_last_name')
    guardian_occupation = request.form.get('guardian_occupation')
    guardian_relationship = request.form.get('guardian_relationship')
    guardian_contact = request.form.get('guardian_contact')

    # Validation
    errors = []
    if not username or not email or not password or not first_name or not last_name:
        errors.append('Required fields are missing.')
    if len(password) < 6:
        errors.append('Password must be at least 6 characters long.')
    if role not in ['student', 'admin', 'super_admin']:
        errors.append('Invalid role.')

    # Check if username already exists
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        errors.append('Username already exists.')

    # Check if email already exists
    existing_email = User.query.filter_by(email=email).first()
    if existing_email:
        errors.append('Email already registered.')

    if errors:
        return jsonify({'success': False, 'message': ' '.join(errors)})

    # Parse birthdate
    birthdate = None
    if birthdate_str:
        try:
            birthdate = datetime.strptime(birthdate_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'success': False, 'message': 'Invalid birthdate format.'})

    # Handle profile picture
    profile_pic_filename = 'default_profile.png'
    if 'profile_pic' in request.files:
        profile_pic = request.files['profile_pic']
        if profile_pic and profile_pic.filename:
            profile_pic_filename = save_profile_picture(profile_pic)

    # Create new user
    user = User(
        username=username,
        first_name=first_name,
        middle_name=middle_name,
        last_name=last_name,
        name_extension=name_extension,
        birthdate=birthdate,
        gender=gender,
        civil_status=civil_status,
        contact_number=contact_number,
        house_number=house_number,
        street=street,
        barangay=barangay,
        municipality=municipality,
        province=province,
        email=email,
        profile_pic=profile_pic_filename,
        role=role,
        father_first_name=father_first_name,
        father_middle_name=father_middle_name,
        father_last_name=father_last_name,
        father_occupation=father_occupation,
        father_contact=father_contact,
        mother_first_name=mother_first_name,
        mother_middle_name=mother_middle_name,
        mother_last_name=mother_last_name,
        mother_occupation=mother_occupation,
        mother_contact=mother_contact,
        guardian_first_name=guardian_first_name,
        guardian_middle_name=guardian_middle_name,
        guardian_last_name=guardian_last_name,
        guardian_occupation=guardian_occupation,
        guardian_relationship=guardian_relationship,
        guardian_contact=guardian_contact
    )

    # Set the password
    user.set_password(password)

    # Add user to database
    db.session.add(user)
    db.session.flush()  # Get the user ID

    # Handle siblings
    sibling_first_names = request.form.getlist('sibling_first_name[]')
    sibling_middle_names = request.form.getlist('sibling_middle_name[]')
    sibling_last_names = request.form.getlist('sibling_last_name[]')
    sibling_ages = request.form.getlist('sibling_age[]')
    sibling_schools = request.form.getlist('sibling_school[]')
    sibling_grade_years = request.form.getlist('sibling_grade_year[]')
    sibling_occupations = request.form.getlist('sibling_occupation[]')

    # Create sibling records
    total_siblings = len(sibling_first_names)
    for i in range(total_siblings):
        if sibling_first_names[i] and sibling_last_names[i]:
            sibling = Sibling(
                first_name=sibling_first_names[i],
                middle_name=sibling_middle_names[i] if i < len(sibling_middle_names) and sibling_middle_names[i] else None,
                last_name=sibling_last_names[i],
                age=int(sibling_ages[i]) if i < len(sibling_ages) and sibling_ages[i] else None,
                school=sibling_schools[i] if i < len(sibling_schools) and sibling_schools[i] else None,
                grade_or_year_level=sibling_grade_years[i] if i < len(sibling_grade_years) and sibling_grade_years[i] else None,
                occupation=sibling_occupations[i] if i < len(sibling_occupations) and sibling_occupations[i] else None,
                user=user
            )
            db.session.add(sibling)

    try:
        db.session.commit()
        log_activity(f'Created new user: {username}')
        return jsonify({'success': True, 'message': 'User created successfully!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error creating user: {str(e)}'})

@app.route('/admin/user/<int:user_id>/assign_batch', methods=['POST'])
@login_required
def assign_user_batch(user_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})
    user = User.query.get_or_404(user_id)
    batch_id = request.form.get('batch_id', type=int)
    if batch_id is None:
        return jsonify({'success': False, 'message': 'Batch ID is required'})
    batch = Batch.query.get(batch_id)
    if not batch:
        return jsonify({'success': False, 'message': 'Batch not found'})
    user.batch_id = batch.id
    db.session.commit()
    log_activity(f'Assigned user {user.username} to batch {batch.name}')
    return jsonify({'success': True, 'message': 'User batch updated'})


@app.route('/admin/batches/seed_12', methods=['POST'])
@login_required
def seed_twelve_batches():
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})
    created = []
    for i in range(1, 13):
        name = f"Batch {i}"
        existing = Batch.query.filter_by(name=name).first()
        if not existing:
            batch = Batch(name=name, description=f"Scholarship batch {i}", year='Permanent', is_active=True)
            db.session.add(batch)
            created.append(name)
    db.session.commit()
    return jsonify({'success': True, 'created': created})


@app.route('/api/chat_message/<int:message_id>/delete', methods=['POST'])
@login_required
def delete_chat_message(message_id):
    msg = ChatMessage.query.get_or_404(message_id)
    # Allow sender or admin/super_admin
    if msg.user_id != current_user.id and current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})
    batch_id = msg.batch_id
    # Delete attachments files are kept on disk; could be removed later
    ChatAttachment.query.filter_by(message_id=msg.id).delete()
    db.session.delete(msg)
    db.session.commit()
    socketio.emit('chat_deleted', {'id': message_id}, room=f'batch_{batch_id}')
    return jsonify({'success': True})


@app.route('/api/batch/<int:batch_id>/clear_messages', methods=['POST'])
@login_required
def clear_batch_conversation(batch_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})
    batch = Batch.query.get_or_404(batch_id)
    ChatMessage.query.filter_by(batch_id=batch_id).delete()
    db.session.commit()
    socketio.emit('conversation_cleared', {'batch_id': batch_id}, room=f'batch_{batch_id}')
    return jsonify({'success': True, 'message': 'All messages cleared'})


@app.route('/api/batch/<int:batch_id>/remove_member/<int:user_id>', methods=['POST'])
@login_required
def remove_batch_member(batch_id, user_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})
    user = User.query.get_or_404(user_id)
    user.batch_id = None
    db.session.commit()
    return jsonify({'success': True, 'message': 'Member removed from batch'})


@app.route('/api/batch/<int:batch_id>/add_members', methods=['POST'])
@login_required
def add_batch_members(batch_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})
    user_ids = request.form.getlist('user_ids[]')
    if not user_ids:
        return jsonify({'success': False, 'message': 'No users selected'})
    for uid in user_ids:
        user = User.query.get(uid)
        if user:
            user.batch_id = batch_id
    db.session.commit()
    return jsonify({'success': True, 'message': f'{len(user_ids)} members added'})



@app.route('/admin/user/<int:user_id>/set_password', methods=['POST'])
@login_required
def admin_set_user_password(user_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})
    user = User.query.get_or_404(user_id)
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    if not new_password or not confirm_password:
        return jsonify({'success': False, 'message': 'Password and confirmation are required.'})
    if new_password != confirm_password:
        return jsonify({'success': False, 'message': 'Passwords do not match.'})
    if len(new_password) < 6:
        return jsonify({'success': False, 'message': 'Password must be at least 6 characters.'})
    user.set_password(new_password)
    db.session.commit()
    log_activity(f'Admin reset password for user {user.username}')
    return jsonify({'success': True, 'message': 'Password updated successfully.'})

@app.route('/admin/user/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    """Delete a user account"""
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    user = User.query.get_or_404(user_id)

    # Prevent self-deletion
    if user.id == current_user.id:
        return jsonify({'success': False, 'message': 'You cannot delete your own account!'})

    # Prevent deletion of other super admins by non-super admins
    if user.role == 'super_admin' and current_user.role != 'super_admin':
        return jsonify({'success': False, 'message': 'Only super admins can delete other super admins!'})

    try:
        # Handle foreign key dependencies before deletion

        # 1. Set approved_by to NULL for documents approved by this user
        Document.query.filter_by(approved_by=user.id).update({'approved_by': None, 'approved_at': None})

        # 2. Set scanned_by to NULL for payouts scanned by this user
        Payout.query.filter_by(scanned_by=user.id).update({'scanned_by': None, 'scanned_at': None})

        # 3. Handle announcements - set author_id to NULL (or delete if preferred)
        Announcement.query.filter_by(author_id=user.id).update({'author_id': None})

        # 4. Handle messages - we need to be careful here
        # For sent messages, set sender_id to NULL
        Message.query.filter_by(sender_id=user.id).update({'sender_id': None})
        # For received messages, set recipient_id to NULL
        Message.query.filter_by(recipient_id=user.id).update({'recipient_id': None})

        # 4.1. Handle message attachments - delete them first
        # Get message IDs first
        message_ids = db.session.query(Message.id).filter(
            db.or_(Message.sender_id == user.id, Message.recipient_id == user.id)
        ).all()
        message_ids = [m[0] for m in message_ids]
        if message_ids:
            MessageAttachment.query.filter(MessageAttachment.message_id.in_(message_ids)).delete(synchronize_session=False)

        # 5. Handle chat messages - set user_id to NULL
        ChatMessage.query.filter_by(user_id=user.id).update({'user_id': None})

        # 6. Handle grades - set user_id to NULL
        Grades.query.filter_by(user_id=user.id).update({'user_id': None})

        # 7. Handle activity logs - delete them first
        ActivityLog.query.filter_by(user_id=user.id).delete()

        # 8. Handle chat attachments - delete them first
        # Get chat message IDs first
        chat_message_ids = db.session.query(ChatMessage.id).filter(ChatMessage.user_id == user.id).all()
        chat_message_ids = [m[0] for m in chat_message_ids]
        if chat_message_ids:
            ChatAttachment.query.filter(ChatAttachment.message_id.in_(chat_message_ids)).delete(synchronize_session=False)

        # Log the deletion before deleting
        print(f"Deleting user: {user.username}")

        # Delete the user (cascade delete will handle applications, siblings, etc.)
        db.session.delete(user)
        db.session.commit()

        print(f"User {user.username} deleted successfully")
        return jsonify({'success': True, 'message': f'User "{user.username}" has been deleted successfully.'})

    except Exception as e:
        db.session.rollback()
        print(f"Error deleting user: {str(e)}")
        return jsonify({'success': False, 'message': f'Error deleting user: {str(e)}'})


@app.route('/admin/batches')
@login_required
def manage_batches():
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))

    search = request.args.get('search', '').strip()

    batches_query = Batch.query
    if search:
        batches_query = batches_query.filter(
            db.or_(
                Batch.name.ilike(f'%{search}%'),
                Batch.description.ilike(f'%{search}%')
            )
        )

    batches = batches_query.order_by(Batch.created_at.desc()).all()
    return render_template('manage_batches.html', batches=batches, now=datetime.now(timezone.utc), search=search)

@app.route('/admin/batches/create', methods=['POST'])
@login_required
def create_batch():
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})
    
    name = request.form.get('name')
    description = request.form.get('description')

    if not name:
        return jsonify({'success': False, 'message': 'Name is required!'})

    batch = Batch(
        name=name,
        description=description,
        is_active=True
    )
    
    db.session.add(batch)
    db.session.commit()
    
    log_activity(f'Batch {name} created')
    return jsonify({'success': True, 'message': 'Batch created successfully!'})

@app.route('/payout_scan')
@login_required
def payout_scan():
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))
    
    return render_template('payout_scan.html')

@app.route('/api/scan_qr', methods=['POST'])
@login_required
def scan_qr():
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file uploaded!'})

    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected!'})

    try:
        # Open image with PIL
        image = Image.open(file)

        # Decode QR code
        qr_data = decode_qr_code(image)

        if qr_data:
            # Parse QR data: payout_userid_date
            parts = qr_data.split('_')
            if len(parts) == 3 and parts[0] == 'payout':
                user_id, valid_date_str = parts[1], parts[2]

                # Get user and application info
                user = User.query.get(int(user_id))
                if user:
                    application = Application.query.filter_by(user_id=user.id, status='approved').first()
                    if application:
                        return jsonify({
                            'success': True,
                            'message': 'QR code scanned successfully!',
                            'user_id': user_id,
                            'user': f'{user.first_name} {user.last_name}',
                            'amount': 800.00,  # Default payout amount
                            'application': {
                                'id': application.id,
                                'user': f'{user.first_name} {user.last_name}',
                                'program': application.program,
                                'status': application.status,
                                'batch': application.batch.name if application.batch else 'Not assigned',
                                'valid_date': valid_date_str
                            }
                        })

            return jsonify({'success': False, 'message': 'Invalid QR code format or expired!'})
        else:
            return jsonify({'success': False, 'message': 'No QR code found in image!'})

    except Exception as e:
        print(f"Error processing QR code: {e}")
        return jsonify({'success': False, 'message': f'Error processing QR code: {str(e)}'})

@app.route('/admin/group_chats')
@login_required
def admin_group_chats():
    """Admin page to select which batch's group chat to view"""
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))
    
    # Get all batches with message counts
    batches = Batch.query.all()
    batch_data = []
    
    for batch in batches:
        message_count = ChatMessage.query.filter_by(batch_id=batch.id).count()
        member_count = User.query.filter_by(batch_id=batch.id, role='user').count()
        
        # Get last message
        last_message = ChatMessage.query.filter_by(batch_id=batch.id)\
            .order_by(ChatMessage.created_at.desc()).first()
        
        batch_data.append({
            'id': batch.id,
            'name': batch.name,
            'description': batch.description,
            'message_count': message_count,
            'member_count': member_count,
            'last_message': last_message
        })
    
    return render_template('admin_group_chats.html', batches=batch_data)

@app.route('/group_chat/<int:batch_id>')
@login_required
def group_chat(batch_id):
    batch = Batch.query.get_or_404(batch_id)
    
    # Check if user belongs to this batch or is admin
    if current_user.batch_id != batch_id and current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))
    
    messages = ChatMessage.query.filter_by(batch_id=batch_id)\
        .order_by(ChatMessage.created_at.asc())\
        .all()
    
    return render_template('group_chat.html', batch=batch, messages=messages)

@app.route('/api/send_group_message', methods=['POST'])
@login_required
def send_group_message():
    batch_id = request.form.get('batch_id')
    content = request.form.get('content')
    
    if not batch_id or not content:
        return jsonify({'success': False, 'message': 'Batch ID and content are required!'})
    
    # Check if user belongs to batch
    batch = Batch.query.get(batch_id)
    if not batch or (current_user.batch_id != int(batch_id) and current_user.role not in ['admin', 'super_admin']):
        return jsonify({'success': False, 'message': 'Access denied!'})
    
    chat_message = ChatMessage(
        user_id=current_user.id,
        batch_id=batch_id,
        content=content
    )
    
    db.session.add(chat_message)
    db.session.flush()
    
    # Handle attachments
    attachments = request.files.getlist('attachments')
    for attachment in attachments:
        if attachment and attachment.filename:
            filename, original_filename = save_document(attachment, app.config['ATTACHMENT_FOLDER'])
            if filename:
                chat_attachment = ChatAttachment(
                    filename=filename,
                    original_filename=original_filename,
                    message_id=chat_message.id
                )
                db.session.add(chat_attachment)
    
    db.session.commit()
    
    # Emit SocketIO event
    # Build attachments payload for inline preview
    atts = []
    for att in chat_message.chat_attachments:
        atts.append({
            'original_filename': att.original_filename,
            'url': url_for('uploaded_file', folder='attachments', filename=att.filename),
            'mime_type': att.mime_type
        })

    socketio.emit('chat_message', {
        'id': chat_message.id,
        'user_id': current_user.id,
        'username': current_user.username,
        'profile_pic': current_user.profile_pic,
        'content': content,
        'created_at': chat_message.created_at.isoformat(),
        'attachments': atts
    }, room=f'batch_{batch_id}')
    
    return jsonify({'success': True, 'message': 'Message sent!'})

# SocketIO Handlers
@socketio.on('join_room')
def handle_join_room(data):
    room = data['room']
    join_room(room)
    emit('user_connected', {
        'user_id': data['user_id'],
        'username': data['username']
    }, room=room)

@socketio.on('leave_room')
def handle_leave_room(data):
    room = data['room']
    leave_room(room)
    emit('user_disconnected', {
        'user_id': data['user_id'],
        'username': data['username']
    }, room=room)

@socketio.on('send_message')
def handle_send_message(data):
    room = data['room']
    emit('chat_message', {
        'user_id': data['user_id'],
        'username': data['username'],
        'content': data['content'],
        'profile_pic': data.get('profile_pic', 'default_profile.png'),
        'timestamp': datetime.now(timezone.utc).isoformat()
    }, room=room)

# File serving routes
@app.route('/uploads/<folder>/<filename>')
def uploaded_file(folder, filename):
    if folder not in ['profiles', 'documents', 'attachments']:
        abort(404)
    try:
        return send_from_directory(os.path.join(app.config['UPLOAD_FOLDER'], folder), filename)
    except FileNotFoundError:
        # If file doesn't exist and it's a profile pic request, return default profile pic
        if folder == 'profiles' and filename == 'default_profile.png':
            return send_from_directory(os.path.join('static', 'img'), 'default_profile.png')
        abort(404)



# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500

@app.errorhandler(413)  # Payload Too Large
def file_too_large(error):
    if request.is_json:
        return jsonify({'error': 'File size exceeds the maximum limit (5MB)'}), 413
    flash('File size exceeds the maximum limit (5MB)', 'error')
    return redirect(request.referrer or url_for('index'))

@app.errorhandler(415)  # Unsupported Media Type
def unsupported_file_type(error):
    if request.is_json:
        return jsonify({'error': 'Unsupported file type. Please use PDF, JPG, or PNG files.'}), 415
    flash('Unsupported file type. Please use PDF, JPG, or PNG files.', 'error')
    return redirect(request.referrer or url_for('index'))

@app.route('/submit_grades/<int:announcement_id>', methods=['GET', 'POST'])
@login_required
def submit_grades(announcement_id):
    announcement = Announcement.query.get_or_404(announcement_id)

    # Check if announcement is payout type and user is approved scholar
    if announcement.announcement_type != 'payout':
        flash('This announcement does not require grade submission.', 'error')
        return redirect(url_for('announcements'))

    # Check if user has approved application
    application = Application.query.filter_by(user_id=current_user.id, status='approved').first()
    if not application:
        flash('Only approved scholars can submit grades for payout announcements.', 'error')
        return redirect(url_for('announcements'))

    # Check if grades already submitted for this announcement
    existing_grades = Grades.query.filter_by(user_id=current_user.id, announcement_id=announcement_id).first()
    if existing_grades:
        flash('You have already submitted grades for this announcement.', 'error')
        return redirect(url_for('announcements'))

    form = GradesForm()

    if request.method == 'GET':
        return render_template('submit_grades.html', form=form, announcement=announcement)

    if form.validate_on_submit():
        # Handle file upload
        grades_file = request.files.get('grades_file')
        filename = None
        if grades_file and grades_file.filename:
            filename, original_filename = save_document(grades_file, app.config['DOCUMENT_FOLDER'])
            if not filename:
                flash('Error uploading grades file. Please try again.', 'error')
                return render_template('submit_grades.html', form=form, announcement=announcement)

        grades = Grades(
            user_id=current_user.id,
            announcement_id=announcement_id,
            semester=form.semester.data,
            academic_year=form.academic_year.data,
            gpa=form.gpa.data,
            grades_file=filename,
            status='pending'
        )

        db.session.add(grades)
        db.session.commit()

        log_activity('Grades submitted for payout announcement')
        flash('Grades submitted successfully! You will receive a QR code via message once approved.', 'success')
        return redirect(url_for('announcements'))

    return render_template('submit_grades.html', form=form, announcement=announcement)

@app.route('/edit_grades/<int:grades_id>', methods=['GET', 'POST'])
@login_required
def edit_grades(grades_id):
    grades = Grades.query.get_or_404(grades_id)

    # Check if user owns the grades
    if grades.user_id != current_user.id:
        flash('Access denied!', 'error')
        return redirect(url_for('announcements'))

    # Only allow editing if status is pending
    if grades.status != 'pending':
        flash('You can only edit pending grades.', 'error')
        return redirect(url_for('announcements'))

    form = GradesForm()

    if request.method == 'GET':
        # Pre-populate form with existing data
        form.semester.data = grades.semester
        form.academic_year.data = grades.academic_year
        form.gpa.data = grades.gpa
        return render_template('edit_grades.html', form=form, grades=grades)

    if form.validate_on_submit():
        # Update grades data
        grades.semester = form.semester.data
        grades.academic_year = form.academic_year.data
        grades.gpa = form.gpa.data
        grades.updated_at = datetime.now(timezone.utc)

        # Handle file upload (only if new file provided)
        grades_file = request.files.get('grades_file')
        if grades_file and grades_file.filename:
            filename, original_filename = save_document(grades_file, app.config['DOCUMENT_FOLDER'])
            if filename:
                # Remove old file if exists
                if grades.grades_file:
                    try:
                        old_file_path = os.path.join(app.config['UPLOAD_FOLDER'], app.config['DOCUMENT_FOLDER'], grades.grades_file)
                        if os.path.exists(old_file_path):
                            os.remove(old_file_path)
                    except Exception as e:
                        print(f"Error removing old file: {e}")

                grades.grades_file = filename
            else:
                flash('Error uploading new grades file. Other changes were saved.', 'warning')

        db.session.commit()

        log_activity('Grades updated')
        flash('Grades updated successfully!', 'success')
        return redirect(url_for('announcements'))

    return render_template('edit_grades.html', form=form, grades=grades)

@app.route('/admin/manage_grades/<int:announcement_id>')
@login_required
def manage_grades(announcement_id):
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('admin_dashboard'))

    announcement = Announcement.query.get_or_404(announcement_id)
    grades_list = Grades.query.filter_by(announcement_id=announcement_id).all()

    return render_template('manage_grades.html', announcement=announcement, grades_list=grades_list)

@app.route('/admin/view_grades/<int:grades_id>')
@login_required
def view_grades(grades_id):
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('admin_dashboard'))

    grades = Grades.query.get_or_404(grades_id)

    return render_template('view_grades.html', grades=grades)

@app.route('/admin/approve_grades/<int:grades_id>', methods=['POST'])
@login_required
def approve_grades(grades_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    grades = Grades.query.get_or_404(grades_id)
    grades.status = 'approved'
    grades.updated_at = datetime.now(timezone.utc)

    # Find the approved application for this user
    application = Application.query.filter_by(user_id=grades.user_id, status='approved').first()
    if not application:
        return jsonify({'success': False, 'message': 'No approved application found for this user!'})

    # Set payout date based on announcement's "when" date
    announcement = grades.announcement
    today = datetime.now(timezone.utc).date()
    
    # Try to parse the "when" field to get payout date
    payout_date = None
    if announcement.when:
        try:
            # Parse the datetime string from announcement.when
            # Format stored is: YYYY-MM-DDTHH:MM
            payout_datetime = datetime.strptime(announcement.when, '%Y-%m-%dT%H:%M')
            payout_date = payout_datetime.date()
            print(f"✓ Using announcement date: {payout_date}")
            
            # Warn if date is in the past
            if payout_date < today:
                print(f"⚠️ WARNING: Payout date {payout_date} is in the PAST! QR code will be immediately expired.")
                print(f"⚠️ Consider updating the announcement date to a future date.")
            elif payout_date == today:
                print(f"ℹ️ Payout date is TODAY ({payout_date}). QR code will be valid today only.")
            else:
                days_until = (payout_date - today).days
                print(f"ℹ️ Payout date is in {days_until} day(s): {payout_date}")
                
        except (ValueError, TypeError) as e:
            print(f"⚠ Could not parse announcement date: {e}")
            # Fallback to tomorrow if parsing fails
            payout_date = datetime.now(timezone.utc).date() + timedelta(days=1)
            print(f"⚠ Using fallback date (tomorrow): {payout_date}")
    else:
        # If no "when" date in announcement, default to tomorrow
        payout_date = datetime.now(timezone.utc).date() + timedelta(days=1)
        print(f"ℹ No announcement date specified, using tomorrow: {payout_date}")
    
    # Check if payout already exists for this user on this date
    existing_payout = Payout.query.filter_by(
        application_id=application.id,
        announcement_id=grades.announcement_id,
        qr_valid_date=payout_date
    ).first()
    
    if existing_payout:
        # If payout already exists, just return success (don't create duplicate)
        return jsonify({
            'success': True, 
            'message': f'Grades approved! Payout QR code already generated for {payout_date.strftime("%B %d, %Y")}.',
            'existing': True
        })

    # Generate UNIQUE QR code for payout - format: payout_userid_announcementid_date
    # Including announcement_id makes each QR unique per payout/announcement
    qr_data = f"payout_{grades.user_id}_{announcement.id}_{payout_date.isoformat()}"
    qr_filename = generate_qr_code(qr_data)

    # Create payout record - ONE-TIME USE, UNIQUE per announcement
    payout = Payout(
        application_id=application.id,
        announcement_id=grades.announcement_id,
        amount=800.00,  # Default amount for payout (can be modified)
        payout_date=payout_date,
        qr_code=qr_filename,
        qr_valid_date=payout_date,  # Valid only on this specific date
        status='pending'  # Will become 'completed' after scanning
    )

    db.session.add(payout)
    db.session.commit()

    # Prepare payout date message
    payout_date_str = payout_date.strftime('%B %d, %Y')
    date_source = "announcement schedule" if announcement.when else "next available date"
    
    # Send QR code via message
    qr_message = Message(
        sender_id=current_user.id,
        recipient_id=grades.user_id,
        subject=f'Payout QR Code - {grades.announcement.title}',
        content=f'''Your grades have been approved! 🎉

Here is your QR code for payout.

📅 Payout Date: {payout_date_str}
💰 Amount: ₱{payout.amount:.2f}
🎯 Valid Date: {payout_date_str} ONLY

⚠️ IMPORTANT:
• This QR code is valid ONLY on {payout_date_str}
• One-time use only (cannot be reused)
• Must present on the exact date

Please download your QR code from the attachment below and present it on the payout date.

Payout schedule based on: {date_source}'''
    )

    db.session.add(qr_message)
    db.session.flush()  # Get message ID

    # Attach QR code file to the message
    message_attachment = MessageAttachment(
        filename=qr_filename,
        original_filename=f"QR_Code_{payout_date}.png",
        message_id=qr_message.id
    )
    db.session.add(message_attachment)
    db.session.commit()

    log_activity(f'Grades approved and QR code sent to {grades.user.username}')
    return jsonify({'success': True, 'message': 'Grades approved and QR code sent!'})

@app.route('/admin/reject_grades/<int:grades_id>', methods=['POST'])
@login_required
def reject_grades(grades_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    grades = Grades.query.get_or_404(grades_id)
    grades.status = 'rejected'
    grades.updated_at = datetime.now(timezone.utc)

    db.session.commit()

    log_activity(f'Grades rejected for {grades.user.username}')
    return jsonify({'success': True, 'message': 'Grades rejected!'})

@app.route('/admin/payout_dashboard')
@login_required
def payout_dashboard():
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('admin_dashboard'))

    today = datetime.now(timezone.utc).date()

    # Get today's payouts by batch
    payouts_by_batch = db.session.query(
        Batch.name,
        Payout.amount,
        User.first_name,
        User.last_name,
        Payout.status,
        Payout.qr_valid_date
    ).join(Application, Payout.application_id == Application.id)\
     .join(User, Application.user_id == User.id)\
     .join(Batch, User.batch_id == Batch.id)\
     .filter(Payout.qr_valid_date == today)\
     .all()

    # Group by batch
    batch_payouts = {}
    for batch_name, amount, first_name, last_name, status, valid_date in payouts_by_batch:
        if batch_name not in batch_payouts:
            batch_payouts[batch_name] = []
        batch_payouts[batch_name].append({
            'name': f'{first_name} {last_name}',
            'amount': amount,
            'status': status,
            'valid_date': valid_date
        })

    return render_template('payout_dashboard.html', batch_payouts=batch_payouts, today=today)

@app.route('/api/verify_payout_qr', methods=['POST'])
@login_required
def verify_payout_qr():
    """Verify QR code and return info WITHOUT marking as completed (Step 1: Scan)"""
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    qr_data = request.form.get('qr_data')
    if not qr_data:
        return jsonify({'success': False, 'message': 'QR data is required!'})

    try:
        # Parse QR data: Support both OLD (3-part) and NEW (4-part) formats
        parts = qr_data.split('_')
        
        # Validate basic format
        if parts[0] != 'payout':
            return jsonify({'success': False, 'message': 'Invalid QR code format!'})
        
        # Handle different formats
        if len(parts) == 3:
            # OLD FORMAT: payout_userid_date (backward compatibility)
            user_id = int(parts[1])
            valid_date_str = parts[2]
            announcement_id = None  # Will match any announcement
            print(f"⚠️ Using OLD QR format (3-part): user_id={user_id}, date={valid_date_str}")
        elif len(parts) == 4:
            # NEW FORMAT: payout_userid_announcementid_date
            user_id = int(parts[1])
            announcement_id = int(parts[2])
            valid_date_str = parts[3]
            print(f"✓ Using NEW QR format (4-part): user_id={user_id}, announcement_id={announcement_id}, date={valid_date_str}")
        else:
            return jsonify({'success': False, 'message': f'Invalid QR code format! Expected 3 or 4 parts, got {len(parts)}'})


        # Parse date for reference
        today = datetime.now(timezone.utc).date()
        valid_date = datetime.fromisoformat(valid_date_str).date()
        
        # Show date info in logs
        days_diff = (valid_date - today).days
        if days_diff > 0:
            print(f"ℹ️ QR intended for future date: {valid_date} ({days_diff} days from now)")
        elif days_diff < 0:
            print(f"ℹ️ QR was intended for past date: {valid_date} ({abs(days_diff)} days ago)")
        else:
            print(f"ℹ️ QR intended for today: {valid_date}")

        # Find payout - check if still pending
        # Build query based on format (old format doesn't filter by announcement_id)
        query_filters = [
            Application.user_id == user_id,
            Payout.qr_valid_date == valid_date,
            Payout.status == 'pending'
        ]
        
        # Only filter by announcement_id if using NEW format
        if announcement_id is not None:
            query_filters.append(Payout.announcement_id == announcement_id)
        
        payout = Payout.query.join(Application).filter(*query_filters).first()

        if not payout:
            # Check if already completed
            completed_query_filters = [
                Application.user_id == user_id,
                Payout.qr_valid_date == valid_date,
                Payout.status == 'completed'
            ]
            
            if announcement_id is not None:
                completed_query_filters.append(Payout.announcement_id == announcement_id)
            
            completed_payout = Payout.query.join(Application).filter(*completed_query_filters).first()
            
            if completed_payout:
                scanned_time = completed_payout.scanned_at.strftime('%B %d, %Y at %I:%M %p') if completed_payout.scanned_at else 'Unknown'
                return jsonify({
                    'success': False, 
                    'message': f'QR code already used! This payout was completed on {scanned_time}. QR codes are one-time use only.'
                })
            else:
                return jsonify({'success': False, 'message': 'Payout record not found! Please verify the QR code.'})

        # Return info WITHOUT marking as completed
        user = payout.application.user
        user_name = f'{user.first_name} {user.last_name}'
        
        # Get 2x2 photo
        photo_2x2 = None
        photo_doc = Document.query.filter_by(
            application_id=payout.application_id,
            document_type='2x2 Photo'
        ).first()
        if photo_doc:
            photo_2x2 = url_for('uploaded_file', folder='documents', filename=photo_doc.filename)
        
        return jsonify({
            'success': True,
            'message': f'QR code verified for {user_name}. Ready to process payout.',
            'user': user_name,
            'user_id': user_id,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'photo_2x2': photo_2x2,
            'program': payout.application.program,
            'school': payout.application.school,
            'batch': user.batch.name if user.batch else 'Not assigned',
            'amount': payout.amount,
            'payout_id': payout.id,
            'payout_date': payout.payout_date.strftime('%B %d, %Y'),
            'qr_data': qr_data,  # Pass QR data for later processing
            'status': 'pending'
        })

    except ValueError as ve:
        return jsonify({'success': False, 'message': f'Invalid data format: {str(ve)}'})
    except Exception as e:
        print(f"Error verifying QR code: {str(e)}")
        return jsonify({'success': False, 'message': f'Error verifying QR: {str(e)}'})

@app.route('/api/scan_payout_qr', methods=['POST'])
@login_required
def scan_payout_qr():
    """Actually process and complete the payout (Step 2: Process Payout Button)"""
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    payout_id = request.form.get('payout_id')
    if not payout_id:
        return jsonify({'success': False, 'message': 'Payout ID is required!'})

    try:
        payout = Payout.query.get_or_404(int(payout_id))
        
        # Verify it's still pending
        if payout.status == 'completed':
            scanned_time = payout.scanned_at.strftime('%B %d, %Y at %I:%M %p') if payout.scanned_at else 'Unknown'
            return jsonify({
                'success': False, 
                'message': f'Payout already completed on {scanned_time}!'
            })

        # Mark payout as completed NOW
        payout.status = 'completed'
        payout.scanned_at = datetime.now(timezone.utc)
        payout.scanned_by = current_user.id

        db.session.commit()

        user = payout.application.user
        user_name = f'{user.first_name} {user.last_name}'
        
        log_activity(f'Payout completed for {user_name} (ID: {user.id}) - Amount: ₱{payout.amount}')
        
        return jsonify({
            'success': True,
            'message': f'Payout of ₱{payout.amount:.2f} completed successfully for {user_name}!',
            'scanned_at': payout.scanned_at.strftime('%B %d, %Y at %I:%M %p')
        })

    except ValueError as ve:
        return jsonify({'success': False, 'message': f'Invalid data format: {str(ve)}'})
    except Exception as e:
        db.session.rollback()
        print(f"Error processing payout: {str(e)}")
        return jsonify({'success': False, 'message': f'Error processing payout: {str(e)}'})

@app.route('/admin/payout_history')
@login_required
def payout_history():
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('admin_dashboard'))

    page = request.args.get('page', 1, type=int)
    per_page = 50

    payouts = Payout.query.order_by(Payout.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template('payout_history.html', payouts=payouts.items, pagination=payouts)

@app.route('/payout_list')
@login_required
def payout_list():
    if current_user.role not in ['admin', 'super_admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('admin_dashboard'))

    # Get filter parameters
    selected_date = request.args.get('date')
    selected_batch = request.args.get('batch')
    search_query = request.args.get('search')
    page = request.args.get('page', 1, type=int)
    per_page = 20

    # Base query
    query = Payout.query.join(Application).join(User)

    # Apply date filter
    if selected_date:
        try:
            filter_date = datetime.strptime(selected_date, '%Y-%m-%d').date()
            query = query.filter(Payout.payout_date == filter_date)
        except ValueError:
            pass  # Invalid date format, ignore filter
    else:
        # Default to today if no date specified
        today = datetime.now(timezone.utc).date()
        selected_date = today.isoformat()
        query = query.filter(Payout.payout_date == today)

    # Apply batch filter
    if selected_batch:
        try:
            batch_id = int(selected_batch)
            query = query.filter(User.batch_id == batch_id)
        except ValueError:
            pass  # Invalid batch ID, ignore filter

    # Apply search filter
    if search_query:
        search_term = f"%{search_query}%"
        query = query.filter(
            db.or_(
                User.first_name.ilike(search_term),
                User.last_name.ilike(search_term),
                User.contact_number.ilike(search_term)
            )
        )

    # Get paginated results
    payouts = query.order_by(Payout.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    # Get summary statistics
    summary_query = Payout.query.join(Application).join(User)
    if selected_date:
        summary_query = summary_query.filter(Payout.payout_date == filter_date)
    if selected_batch:
        summary_query = summary_query.filter(User.batch_id == batch_id)
    if search_query:
        summary_query = summary_query.filter(
            db.or_(
                User.first_name.ilike(search_term),
                User.last_name.ilike(search_term),
                User.contact_number.ilike(search_term)
            )
        )

    summary = {
        'completed': summary_query.filter(Payout.status == 'completed').count(),
        'pending': summary_query.filter(Payout.status == 'pending').count(),
        'total_amount': summary_query.with_entities(db.func.sum(Payout.amount)).scalar() or 0,
        'total_scholars': summary_query.distinct(Payout.application_id).count()
    }

    # Get all batches for filter dropdown
    batches = Batch.query.filter_by(is_active=True).order_by(Batch.name.asc()).all()

    # Get today for default date
    today = datetime.now(timezone.utc).date().isoformat()

    return render_template('payout_list.html',
                         payouts=payouts.items,
                         pagination=payouts,
                         summary=summary,
                         selected_date=selected_date,
                         selected_batch=selected_batch,
                         search_query=search_query,
                         batches=batches,
                         today=today)

@app.route('/admin/delete_application/<int:application_id>', methods=['DELETE'])
@login_required
def delete_application(application_id):
    if current_user.role not in ['admin', 'super_admin']:
        return jsonify({'success': False, 'message': 'Access denied!'})

    application = Application.query.get_or_404(application_id)

    try:
        # Handle foreign key dependencies before deletion

        # 1. Delete associated documents (files will remain on disk)
        Document.query.filter_by(application_id=application_id).delete()

        # 2. Delete associated grades
        Grades.query.filter_by(user_id=application.user_id).filter(
            Grades.announcement_id.in_(
                db.session.query(Announcement.id).filter_by(announcement_type='payout')
            )
        ).delete(synchronize_session=False)

        # 3. Delete associated payouts
        Payout.query.filter_by(application_id=application_id).delete()

        # 4. Remove user from batch if assigned
        if application.user.batch_id:
            application.user.batch_id = None

        # Log the deletion
        log_activity(f'Deleted application {application_id} for user {application.user.username}')

        # Delete the application
        db.session.delete(application)
        db.session.commit()

        return jsonify({'success': True, 'message': 'Application deleted successfully!'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error deleting application: {str(e)}'})

@app.route('/logout')
@login_required
def logout():
    log_activity('User logged out')
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')

        print(f"Forgot password request for email: {email}")

        if not email:
            return jsonify({'success': False, 'message': 'Email is required'})

        user = User.query.filter_by(email=email).first()
        if not user:
            print("User not found")
            return jsonify({'success': False, 'message': 'No account found with this email address'})

        # Generate OTP
        otp = generate_otp()
        print(f"Generated OTP: {otp}")
        expires_at = (datetime.now(timezone.utc) + timedelta(minutes=15)).replace(tzinfo=None)

        # Save OTP to user
        user.reset_token = otp
        user.reset_expires = expires_at
        db.session.commit()
        print("OTP saved to database")

        # Send email
        if send_reset_email(email, otp):
            return jsonify({'success': True, 'message': 'Password reset OTP sent to your email', 'redirect_url': url_for('reset_password', email=email)})
        else:
            return jsonify({'success': False, 'message': 'Failed to send reset email. Please try again.'})

    return render_template('forgot_password.html')

@app.route('/reset_password/<token>', methods=['GET', 'POST'])
@app.route('/reset_password', methods=['GET', 'POST'])
def reset_password(token=None):
    if request.method == 'POST':
        otp = request.form.get('otp')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')

        if not all([otp, new_password, confirm_password]):
            return jsonify({'success': False, 'message': 'All fields are required'})

        if new_password != confirm_password:
            return jsonify({'success': False, 'message': 'Passwords do not match'})

        if len(new_password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters long'})

        # Find user by OTP
        user = User.query.filter_by(reset_token=otp).first()
        if not user:
            return jsonify({'success': False, 'message': 'Invalid or expired reset code'})

        # Check if OTP is expired
        if user.reset_expires < datetime.now(timezone.utc):
            return jsonify({'success': False, 'message': 'Reset code has expired. Please request a new one.'})

        # Update password
        user.set_password(new_password)
        user.reset_token = None
        user.reset_expires = None
        db.session.commit()

        return jsonify({'success': True, 'message': 'Password reset successfully'})

    email = request.args.get('email')
    return render_template('reset_password.html', token=token, email=email)

@app.route('/api/verify_otp', methods=['POST'])
def api_verify_otp():
    """AJAX endpoint to verify OTP code"""
    otp = request.form.get('otp')
    print(f"DEBUG: OTP verification attempt with OTP: {otp}")

    if not otp:
        print("DEBUG: No OTP provided")
        return jsonify({'success': False, 'message': 'OTP code is required'})

    # Find user by OTP
    user = User.query.filter_by(reset_token=otp).first()
    if not user:
        print(f"DEBUG: No user found with OTP: {otp}")
        return jsonify({'success': False, 'message': 'Invalid reset code'})

    print(f"DEBUG: User found: {user.username}, expires: {user.reset_expires}")

    # Check if OTP is expired
    if user.reset_expires < datetime.utcnow():
        print("DEBUG: OTP expired")
        return jsonify({'success': False, 'message': 'Reset code has expired. Please request a new one.'})

    print("DEBUG: OTP verified successfully")
    return jsonify({'success': True, 'message': 'OTP verified successfully'})

@app.route('/api/reset_password', methods=['POST'])
def api_reset_password():
    """AJAX endpoint for password reset without token"""
    otp = request.form.get('otp')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')

    if not all([otp, new_password, confirm_password]):
        return jsonify({'success': False, 'message': 'All fields are required'})

    if new_password != confirm_password:
        return jsonify({'success': False, 'message': 'Passwords do not match'})

    if len(new_password) < 6:
        return jsonify({'success': False, 'message': 'Password must be at least 6 characters long'})

    # Find user by OTP
    user = User.query.filter_by(reset_token=otp).first()
    if not user:
        return jsonify({'success': False, 'message': 'Invalid or expired reset code'})

    # Check if OTP is expired
    if user.reset_expires < datetime.utcnow():
        return jsonify({'success': False, 'message': 'Reset code has expired. Please request a new one.'})

    # Update password
    user.set_password(new_password)
    user.reset_token = None
    user.reset_expires = None
    db.session.commit()

    return jsonify({'success': True, 'message': 'Password reset successfully'})

# ============================================
# SUPPORT SYSTEM ROUTES
# ============================================

@app.route('/support')
@login_required
def support():
    """Support page - not available for super_admin"""
    if current_user.role == 'super_admin':
        flash('Support system is not available for super admins.', 'warning')
        return redirect(url_for('admin_dashboard'))
    
    # Get user's tickets
    tickets = SupportTicket.query.filter_by(user_id=current_user.id)\
        .order_by(SupportTicket.created_at.desc())\
        .all()
    
    return render_template('support.html', tickets=tickets)

@app.route('/support/ticket/create', methods=['POST'])
@login_required
def create_support_ticket():
    """Create new support ticket"""
    if current_user.role == 'super_admin':
        flash('Support system is not available for super admins.', 'warning')
        return redirect(url_for('admin_dashboard'))
    
    subject = request.form.get('subject')
    category = request.form.get('category', 'General')
    priority = request.form.get('priority', 'normal')
    initial_message = request.form.get('message')
    
    if not subject or not initial_message:
        flash('Subject and message are required!', 'error')
        return redirect(url_for('support'))
    
    # Generate ticket number
    ticket_number = f"TICKET-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
    
    # Create ticket
    ticket = SupportTicket(
        ticket_number=ticket_number,
        subject=subject,
        category=category,
        priority=priority,
        user_id=current_user.id,
        status='open'
    )
    db.session.add(ticket)
    db.session.flush()
    
    # Add initial message
    msg = SupportMessage(
        ticket_id=ticket.id,
        sender_id=current_user.id,
        message=initial_message,
        is_bot=False
    )
    db.session.add(msg)
    
    # Auto-response from bot
    bot_response = support_bot.get_response(initial_message)
    bot_msg = SupportMessage(
        ticket_id=ticket.id,
        sender_id=current_user.id,  # Use same user for bot
        message=bot_response,
        is_bot=True
    )
    db.session.add(bot_msg)
    
    db.session.commit()
    
    # Send email notification to admin
    try:
        send_support_notification_email(ticket, initial_message)
    except Exception as e:
        print(f"Failed to send email: {e}")
    
    flash(f'Support ticket {ticket_number} created successfully! Our AI assistant has responded.', 'success')
    return redirect(url_for('view_support_ticket', ticket_id=ticket.id))

@app.route('/support/ticket/<int:ticket_id>')
@login_required
def view_support_ticket(ticket_id):
    """View specific support ticket"""
    if current_user.role == 'super_admin':
        flash('Support system is not available for super admins.', 'warning')
        return redirect(url_for('admin_dashboard'))
    
    ticket = SupportTicket.query.get_or_404(ticket_id)
    
    # Check access
    if current_user.role not in ['admin', 'super_admin']:
        if ticket.user_id != current_user.id:
            flash('Access denied!', 'error')
            return redirect(url_for('support'))
    
    # Mark unread messages as read
    for msg in ticket.messages:
        if msg.sender_id != current_user.id and not msg.read_at:
            msg.read_at = datetime.now(timezone.utc)
    db.session.commit()
    
    return render_template('support_ticket.html', ticket=ticket)

@app.route('/support/ticket/<int:ticket_id>/message', methods=['POST'])
@login_required
def send_support_message(ticket_id):
    """Send message in support ticket"""
    ticket = SupportTicket.query.get_or_404(ticket_id)
    
    # Check access
    if current_user.role not in ['admin', 'super_admin']:
        if ticket.user_id != current_user.id:
            return jsonify({'success': False, 'message': 'Access denied'})
    
    message_text = request.form.get('message')
    request_human = request.form.get('request_human', 'false') == 'true'
    
    if not message_text:
        return jsonify({'success': False, 'message': 'Message cannot be empty'})
    
    # Add user message
    msg = SupportMessage(
        ticket_id=ticket.id,
        sender_id=current_user.id,
        message=message_text,
        is_bot=False
    )
    db.session.add(msg)
    
    # Update ticket status
    ticket.updated_at = datetime.now(timezone.utc)
    if ticket.status == 'resolved' or ticket.status == 'closed':
        ticket.status = 'open'  # Reopen if closed
    
    # If requesting human assistant
    if request_human and current_user.role != 'admin':
        ticket.status = 'in_progress'
        
        # Send email to admin
        try:
            send_live_assistant_request_email(ticket, message_text)
        except Exception as e:
            print(f"Failed to send email: {e}")
        
        # Bot response
        bot_response = ("I've notified our support team! An admin will take over this chat shortly. "
                       "Please wait for their response. Average response time: 5-10 minutes during office hours.")
        bot_msg = SupportMessage(
            ticket_id=ticket.id,
            sender_id=current_user.id,
            message=bot_response,
            is_bot=True
        )
        db.session.add(bot_msg)
    
    # Auto bot response if not admin and not requesting human
    elif current_user.role != 'admin' and not request_human:
        bot_response = support_bot.get_response(message_text)
        bot_msg = SupportMessage(
            ticket_id=ticket.id,
            sender_id=current_user.id,
            message=bot_response,
            is_bot=True
        )
        db.session.add(bot_msg)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Message sent successfully'
    })

@app.route('/support/ticket/<int:ticket_id>/resolve', methods=['POST'])
@login_required
def resolve_support_ticket(ticket_id):
    """Resolve support ticket"""
    ticket = SupportTicket.query.get_or_404(ticket_id)
    
    # Only admin or ticket owner can resolve
    if current_user.role not in ['admin'] and ticket.user_id != current_user.id:
        return jsonify({'success': False, 'message': 'Access denied'})
    
    ticket.status = 'resolved'
    ticket.resolved_at = datetime.now(timezone.utc)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Ticket resolved successfully'})

@app.route('/support/ticket/<int:ticket_id>/rate', methods=['POST'])
@login_required
def rate_support_ticket(ticket_id):
    """Rate resolved ticket"""
    ticket = SupportTicket.query.get_or_404(ticket_id)
    
    if ticket.user_id != current_user.id:
        return jsonify({'success': False, 'message': 'Access denied'})
    
    if ticket.status != 'resolved':
        return jsonify({'success': False, 'message': 'Can only rate resolved tickets'})
    
    rating = request.form.get('rating', type=int)
    feedback = request.form.get('feedback', '')
    
    if rating < 1 or rating > 5:
        return jsonify({'success': False, 'message': 'Invalid rating'})
    
    ticket.rating = rating
    ticket.feedback = feedback
    ticket.status = 'closed'
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Thank you for your feedback!'})

@app.route('/admin/support')
@login_required
def admin_support():
    """Admin support dashboard"""
    if current_user.role not in ['admin']:
        flash('Access denied!', 'error')
        return redirect(url_for('dashboard'))
    
    # Get all tickets
    status_filter = request.args.get('status', 'all')
    
    query = SupportTicket.query
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    tickets = query.order_by(
        SupportTicket.priority.desc(),
        SupportTicket.created_at.desc()
    ).all()
    
    # Statistics
    stats = {
        'total': SupportTicket.query.count(),
        'open': SupportTicket.query.filter_by(status='open').count(),
        'in_progress': SupportTicket.query.filter_by(status='in_progress').count(),
        'resolved': SupportTicket.query.filter_by(status='resolved').count(),
        'closed': SupportTicket.query.filter_by(status='closed').count(),
    }
    
    return render_template('admin_support.html', tickets=tickets, stats=stats, status_filter=status_filter)

@app.route('/admin/support/ticket/<int:ticket_id>/assign', methods=['POST'])
@login_required
def assign_support_ticket(ticket_id):
    """Assign ticket to admin"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'})
    
    ticket = SupportTicket.query.get_or_404(ticket_id)
    ticket.assigned_to = current_user.id
    ticket.status = 'in_progress'
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Ticket assigned to you'})

def send_support_notification_email(ticket, message):
    """Send email to admin when new ticket created"""
    try:
        admin_email = 'shecares001@gmail.com'
        
        subject = f'New Support Ticket: {ticket.ticket_number}'
        body = f"""
New support ticket created!

Ticket Number: {ticket.ticket_number}
Subject: {ticket.subject}
Category: {ticket.category}
Priority: {ticket.priority}
From: {ticket.user.first_name} {ticket.user.last_name} ({ticket.user.email})

Message:
{message}

View ticket: http://localhost:5000/support/ticket/{ticket.id}

---
Scholar ng Bayan Support System
        """
        
        msg = MIMEMultipart()
        msg['From'] = 'noreply@scholarngbayan.com'
        msg['To'] = admin_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        # Note: Configure SMTP settings in production
        print(f"Email notification sent for ticket {ticket.ticket_number}")
        
    except Exception as e:
        print(f"Error sending email: {e}")

def send_live_assistant_request_email(ticket, message):
    """Send email when user requests live assistant"""
    try:
        admin_email = 'shecares001@gmail.com'
        
        subject = f'URGENT: Live Assistant Requested - {ticket.ticket_number}'
        body = f"""
A user has requested live assistant support!

Ticket Number: {ticket.ticket_number}
Subject: {ticket.subject}
From: {ticket.user.first_name} {ticket.user.last_name}
Email: {ticket.user.email}
Phone: {ticket.user.contact_number}

Latest Message:
{message}

CLICK HERE TO RESPOND: http://localhost:5000/support/ticket/{ticket.id}

Please respond as soon as possible!

---
Scholar ng Bayan Support System
        """
        
        msg = MIMEMultipart()
        msg['From'] = 'noreply@scholarngbayan.com'
        msg['To'] = admin_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        print(f"Live assistant email sent for ticket {ticket.ticket_number}")
        
    except Exception as e:
        print(f"Error sending email: {e}")

if __name__ == '__main__':
    with app.app_context():
        create_upload_dirs()
        db.create_all()

        # Create default admin user if not exists
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@scholarngbayan.com',
                first_name='System',
                middle_name='',
                last_name='Administrator',
                name_extension='',
                birthdate=datetime(1990, 1, 1).date(),
                gender='Male',
                civil_status='Single',
                contact_number='+639000000000',
                house_number='123',
                street='Main Street',
                barangay='Poblacion',
                municipality='General Tinio',
                province='Nueva Ecija',
                current_school=None,
                school_address=None,
                school_type=None,
                role='super_admin',
                profile_pic='default_profile.png'
            )
            admin.set_password('admin123')
            db.session.add(admin)

            # Create 12 default batches
            for i in range(1, 13):
                batch_name = f"Batch {i}"
                # Check if batch already exists
                if not Batch.query.filter_by(name=batch_name).first():
                    batch = Batch(
                        name=batch_name,
                        description=f"Scholarship batch {i}",
                        is_active=True
                    )
                    db.session.add(batch)

            db.session.commit()
            print("="*50)
            print("Scholar ng Bayan System Initialized!")
            print("="*50)
            print("Default admin user created:")
            print("Username: admin")
            print("Password: admin123")
            print("\nCreated 12 default batches (Batch 1 to Batch 12)")
            print("="*50)

    # Check if running in production (with ngrok)
    import os
    if os.getenv('USE_NGROK', 'false').lower() == 'true':
        from pyngrok import ngrok
        # Set up ngrok tunnel
        public_url = ngrok.connect(5000)
        print(f" * ngrok tunnel: {public_url}")
        print(" * Use this URL to access your app from mobile devices")

    # OPTIMIZED for PythonAnywhere deployment
    # Set to False for production, limit workers/threads for free tier
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)  # Allow for dev, remove in production
