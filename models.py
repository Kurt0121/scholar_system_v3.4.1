from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timezone
import os

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128))
    first_name = db.Column(db.String(100), nullable=False)
    middle_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100), nullable=False)
    name_extension = db.Column(db.String(10))  # Jr., Sr., III, etc.
    birthdate = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)  # Male/Female
    civil_status = db.Column(db.String(20), nullable=False)  # Single/Married/etc.
    contact_number = db.Column(db.String(20), nullable=False)
    
    # Address details
    house_number = db.Column(db.String(20))
    street = db.Column(db.String(100))
    barangay = db.Column(db.String(100), nullable=False)
    municipality = db.Column(db.String(100), nullable=False)
    province = db.Column(db.String(100), nullable=False)
    

    
    profile_pic = db.Column(db.String(255), default='default_profile.png')
    role = db.Column(db.String(20), default='student')
    is_active = db.Column(db.Boolean, default=True)
    reset_token = db.Column(db.String(6))  # 6-digit OTP
    reset_expires = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Parent Information (all optional)
    father_first_name = db.Column(db.String(100), nullable=True)
    father_last_name = db.Column(db.String(100), nullable=True)
    father_middle_name = db.Column(db.String(100), nullable=True)
    father_occupation = db.Column(db.String(200), nullable=True)
    father_education = db.Column(db.String(200), nullable=True)
    father_contact = db.Column(db.String(20), nullable=True)
    father_email = db.Column(db.String(120), nullable=True)
    father_monthly_income = db.Column(db.Float, nullable=True)
    
    mother_first_name = db.Column(db.String(100), nullable=True)
    mother_last_name = db.Column(db.String(100), nullable=True)
    mother_middle_name = db.Column(db.String(100), nullable=True)
    mother_occupation = db.Column(db.String(200), nullable=True)
    mother_education = db.Column(db.String(200), nullable=True)
    mother_contact = db.Column(db.String(20), nullable=True)
    mother_email = db.Column(db.String(120), nullable=True)
    mother_monthly_income = db.Column(db.Float, nullable=True)
    
    guardian_first_name = db.Column(db.String(100))
    guardian_last_name = db.Column(db.String(100))
    guardian_middle_name = db.Column(db.String(100))
    guardian_occupation = db.Column(db.String(200))
    guardian_education = db.Column(db.String(200))
    guardian_contact = db.Column(db.String(20))
    guardian_email = db.Column(db.String(120))
    guardian_monthly_income = db.Column(db.Float)
    guardian_relationship = db.Column(db.String(50))
    
    # Siblings Information
    siblings = db.relationship('Sibling', back_populates='user', cascade='all, delete-orphan')
    
    # Relationships
    batch_id = db.Column(db.Integer, db.ForeignKey('batches.id'))
    batch = db.relationship('Batch', back_populates='users')
    applications = db.relationship('Application', back_populates='user', cascade='all, delete-orphan')
    announcements = db.relationship('Announcement', back_populates='author')
    activity_logs = db.relationship('ActivityLog', back_populates='user')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_unread_messages_count(self):
        # Simple count without is_archived for now
        try:
            return db.session.query(Message).filter_by(
                recipient_id=self.id, 
                is_read=False
            ).count()
        except Exception:
            return 0

class Batch(db.Model):
    __tablename__ = 'batches'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    users = db.relationship('User', back_populates='batch')
    applications = db.relationship('Application', back_populates='batch')

class Parent(db.Model):
    __tablename__ = 'parents'
    
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    middle_name = db.Column(db.String(100))
    occupation = db.Column(db.String(200))
    educational_attainment = db.Column(db.String(200))
    contact_number = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    age = db.Column(db.Integer)
    monthly_income = db.Column(db.Float)
    relationship = db.Column(db.String(50))  # Father/Mother/Guardian
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    applications = db.relationship('Application', back_populates='parent')

# First sibling class removed

class Application(db.Model):
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    program = db.Column(db.String(200), nullable=False)
    school = db.Column(db.String(200), nullable=False)
    school_address = db.Column(db.Text, nullable=False)
    school_type = db.Column(db.String(20), nullable=False)  # Public/Private
    course = db.Column(db.String(200), nullable=False)
    year_level = db.Column(db.String(50), nullable=False)
    gpa = db.Column(db.Float, nullable=False)
    family_income = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default='pending')
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Parent relationship
    parent_id = db.Column(db.Integer, db.ForeignKey('parents.id'))
    parent = db.relationship('Parent', back_populates='applications')
    
    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey('batches.id'))
    
    # Relationships
    user = db.relationship('User', back_populates='applications')
    batch = db.relationship('Batch', back_populates='applications')
    documents = db.relationship('Document', back_populates='application', cascade='all, delete-orphan')
    payouts = db.relationship('Payout', back_populates='application', cascade='all, delete-orphan')

class Document(db.Model):
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    document_type = db.Column(db.String(100), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    approval_status = db.Column(db.String(50), default='pending') # pending, approved, rejected
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_at = db.Column(db.DateTime)
    
    # Foreign key
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    
    # Relationships
    application = db.relationship('Application', back_populates='documents')

class Grades(db.Model):
    __tablename__ = 'grades'

    id = db.Column(db.Integer, primary_key=True)
    semester = db.Column(db.String(50), nullable=False)  # 1st Semester, 2nd Semester
    academic_year = db.Column(db.String(20), nullable=False)  # 2023-2024
    gpa = db.Column(db.Float, nullable=False)
    grades_file = db.Column(db.String(255))  # File path for uploaded grades file
    status = db.Column(db.String(50), default='pending')  # pending, approved, rejected
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    announcement_id = db.Column(db.Integer, db.ForeignKey('announcements.id'), nullable=False)

    # Relationships
    user = db.relationship('User', backref='grades')
    announcement = db.relationship('Announcement', back_populates='grades')

class Payout(db.Model):
    __tablename__ = 'payouts'

    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    payout_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(50), default='pending')  # pending, completed, cancelled
    remarks = db.Column(db.Text)
    qr_code = db.Column(db.String(255))
    qr_valid_date = db.Column(db.Date, nullable=False)  # Date when QR is valid
    scanned_at = db.Column(db.DateTime)
    scanned_by = db.Column(db.Integer, db.ForeignKey('users.id'))  # Admin who scanned
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Foreign keys
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    announcement_id = db.Column(db.Integer, db.ForeignKey('announcements.id'), nullable=False)

    # Relationships
    application = db.relationship('Application', back_populates='payouts')
    announcement = db.relationship('Announcement', back_populates='payouts')
    scanner = db.relationship('User', foreign_keys=[scanned_by], backref='scanned_payouts')

class Announcement(db.Model):
    __tablename__ = 'announcements'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    announcement_type = db.Column(db.String(50), default='general')  # general, payout, etc.
    when = db.Column(db.String(200))
    where = db.Column(db.String(200))
    what = db.Column(db.String(200))
    is_pinned = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Foreign key
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Relationships
    author = db.relationship('User', back_populates='announcements')
    grades = db.relationship('Grades', back_populates='announcement', cascade='all, delete-orphan')
    payouts = db.relationship('Payout', back_populates='announcement', cascade='all, delete-orphan')

class Message(db.Model):
    __tablename__ = 'messages'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime)
    is_archived = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships - USE DIFFERENT BACKREF NAMES
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages')
    recipient = db.relationship('User', foreign_keys=[recipient_id], backref='received_messages')
    attachments = db.relationship('MessageAttachment', back_populates='message', cascade='all, delete-orphan')

class MessageAttachment(db.Model):
    __tablename__ = 'message_attachments'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign key
    message_id = db.Column(db.Integer, db.ForeignKey('messages.id'), nullable=False)
    
    # Relationships
    message = db.relationship('Message', back_populates='attachments')

class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey('batches.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships - USE UNIQUE BACKREF NAMES
    user = db.relationship('User', backref='user_chat_messages')
    batch = db.relationship('Batch', backref='batch_chat_messages')

class ChatAttachment(db.Model):
    __tablename__ = 'chat_attachments'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    message_id = db.Column(db.Integer, db.ForeignKey('chat_messages.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.Integer)
    mime_type = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    message = db.relationship('ChatMessage', backref='chat_attachments')

class Sibling(db.Model):
    __tablename__ = 'siblings'
    
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    middle_name = db.Column(db.String(100))
    age = db.Column(db.Integer, nullable=False)
    educational_attainment = db.Column(db.String(200))
    school = db.Column(db.String(200))
    grade_or_year_level = db.Column(db.String(50))
    monthly_income = db.Column(db.Float)
    occupation = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign key
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relationship
    user = db.relationship('User', back_populates='siblings')

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(200), nullable=False)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign key
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relationships
    user = db.relationship('User', back_populates='activity_logs')

class SupportTicket(db.Model):
    __tablename__ = 'support_tickets'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    subject = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # Technical, Account, General, etc.
    priority = db.Column(db.String(20), default='normal')  # low, normal, high, urgent
    status = db.Column(db.String(20), default='open')  # open, in_progress, resolved, closed
    
    # User who created the ticket
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Admin assigned to ticket (optional)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    resolved_at = db.Column(db.DateTime, nullable=True)
    
    # Ratings (after resolution)
    rating = db.Column(db.Integer, nullable=True)  # 1-5 stars
    feedback = db.Column(db.Text, nullable=True)
    
    # Relationships
    user = db.relationship('User', foreign_keys=[user_id], backref='support_tickets')
    assigned_admin = db.relationship('User', foreign_keys=[assigned_to], backref='assigned_tickets')
    messages = db.relationship('SupportMessage', back_populates='ticket', cascade='all, delete-orphan', order_by='SupportMessage.created_at')

class SupportMessage(db.Model):
    __tablename__ = 'support_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('support_tickets.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_bot = db.Column(db.Boolean, default=False)  # True if from AI bot
    is_internal = db.Column(db.Boolean, default=False)  # Admin notes
    attachment = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    read_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    ticket = db.relationship('SupportTicket', back_populates='messages')
    sender = db.relationship('User', backref='support_messages_sent')
