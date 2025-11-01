# 🎓 Scholar ng Bayan - Scholarship Management System

A comprehensive scholarship management system built with Flask for "She Cares Foundation" in Taguig City.

![Python](https://img.shields.io/badge/python-3.10-blue)
![Flask](https://img.shields.io/badge/flask-3.0-green)
![License](https://img.shields.io/badge/license-MIT-blue)

---

## ✨ Features

### 👥 User Management
- ✅ User registration and authentication
- ✅ Remember Me functionality (30 days)
- ✅ Password reset with OTP via email
- ✅ Profile management with photo upload
- ✅ Role-based access control (User, Admin, Super Admin)

### 📝 Scholarship Application
- ✅ Online application form
- ✅ Document upload (ID, Birth Certificate, Grades, etc.)
- ✅ Application status tracking
- ✅ Progress tracker for applicants
- ✅ One application per user restriction

### 💰 Payout Management
- ✅ QR code generation for payouts
- ✅ QR code scanning for verification (mobile & upload)
- ✅ Payout history tracking
- ✅ Admin payout dashboard

### 📢 Communication
- ✅ Announcement system
- ✅ Direct messaging between admin and users
- ✅ Group chat by batch
- ✅ Real-time chat with SocketIO
- ✅ File attachments in messages

### 🎯 Support System
- ✅ AI chatbot for instant help
- ✅ Live assistant escalation
- ✅ Ticket management
- ✅ Admin support dashboard
- ✅ Email notifications
- ✅ Rating system

### 📊 Admin Features
- ✅ Application management
- ✅ User management
- ✅ Batch management
- ✅ Grade recording
- ✅ Statistics dashboard
- ✅ Activity logs
- ✅ Support ticket management

### 📱 Mobile Responsive
- ✅ Optimized for mobile devices
- ✅ Touch-friendly interface
- ✅ Comfortable font sizes
- ✅ Mobile-first design

---

## 🚀 Technology Stack

**Backend:**
- Python 3.10
- Flask 3.0
- SQLAlchemy (SQLite)
- Flask-Login
- Flask-SocketIO

**Frontend:**
- Bootstrap 5
- jQuery
- Font Awesome icons
- HTML5/CSS3

**Features:**
- QR Code generation/scanning
- Image processing (Pillow)
- Email notifications (SMTP)
- Real-time chat (WebSockets)

---

## 📦 Installation

### Local Development

1. **Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/scholar-ng-bayan.git
cd scholar-ng-bayan
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Initialize database**
```bash
python init_db.py
```

5. **Run the application**
```bash
python app.py
```

6. **Access the app**
```
http://localhost:5000
```

---

## 🌐 Deployment

### PythonAnywhere (Recommended)

Follow the **QUICK_START.md** or **DEPLOYMENT_GUIDE.md** for step-by-step instructions.

**Quick Summary:**
1. Create free PythonAnywhere account
2. Upload files or clone from GitHub
3. Setup virtual environment
4. Configure WSGI and static files
5. Launch!

---

## 🔧 Configuration

### Email Settings (config.py)
```python
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
SMTP_USERNAME = 'your-email@gmail.com'
SMTP_PASSWORD = 'your-app-password'
```

### Security Settings
```python
SECRET_KEY = 'your-secret-key-here'
REMEMBER_COOKIE_DURATION = timedelta(days=30)
```

### File Upload Settings
```python
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
```

---

## 👤 Default Admin Account

After running `init_db.py`, create an admin account:

```python
from app import app, db
from models import User
from werkzeug.security import generate_password_hash

with app.app_context():
    admin = User(
        username='admin',
        email='admin@example.com',
        password_hash=generate_password_hash('admin123'),
        first_name='Admin',
        last_name='User',
        role='super_admin',
        is_active=True
    )
    db.session.add(admin)
    db.session.commit()
```

---

## 📁 Project Structure

```
scholar_system_v3.4.1/
├── app.py                      # Main application
├── config.py                   # Configuration
├── models.py                   # Database models
├── forms.py                    # WTForms
├── support_bot.py              # AI chatbot logic
├── init_db.py                  # Database initialization
├── requirements.txt            # Python dependencies
├── templates/                  # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── dashboard.html
│   ├── support.html
│   └── ...
├── static/                     # Static files
│   ├── css/
│   ├── js/
│   ├── img/
│   └── uploads/               # User uploads
└── instance/                   # Instance-specific files
```

---

## 🎨 Features in Detail

### AI Support Bot
- Answers common questions about:
  - Applications
  - Documents
  - Payout process
  - System usage
- Escalates to live assistant when needed
- Email notifications to admin

### QR Code System
- Unique QR codes for each payout
- Supports both 3-part and 4-part formats
- Mobile camera scanning
- File upload scanning
- Manual entry fallback

### Progress Tracker
- Visual timeline of application status
- Document submission tracking
- Grade recording status
- Real-time updates

---

## 🔒 Security Features

- ✅ Password hashing (Werkzeug)
- ✅ CSRF protection
- ✅ Rate limiting
- ✅ Session management
- ✅ Secure cookie handling
- ✅ Input validation
- ✅ SQL injection prevention (SQLAlchemy)

---

## 🐛 Troubleshooting

### Database Issues
```bash
python init_db.py  # Recreate database
```

### Module Not Found
```bash
pip install -r requirements.txt
```

### Port Already in Use
Change port in app.py:
```python
socketio.run(app, debug=True, port=5001)
```

---

## 📞 Support

For issues and questions:
- Email: shecares001@gmail.com
- Create an issue on GitHub

---

## 📄 License

MIT License - feel free to use for your scholarship programs!

---

## 👏 Acknowledgments

Built with ❤️ for **She Cares Foundation**, Taguig City

Special thanks to all scholars and administrators using this system!

---

## 🔄 Updates

### Version 3.4.1 (Current)
- ✅ Support system with AI chatbot
- ✅ Remember Me functionality
- ✅ Mobile responsive improvements
- ✅ QR code upload fixes
- ✅ Dark mode alignment fixes
- ✅ Enhanced email notifications

---

## 🚀 Future Plans

- [ ] SMS notifications
- [ ] Multi-language support (Filipino/English)
- [ ] Advanced analytics
- [ ] Mobile app
- [ ] Export reports to PDF/Excel

---

**Made with 💖 for Filipino scholars**
