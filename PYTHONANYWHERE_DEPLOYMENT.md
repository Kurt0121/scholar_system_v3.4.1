# PythonAnywhere Deployment Guide (GitHub Method)
## Scholar ng Bayan v3.5

---

## 🚀 GITHUB DEPLOYMENT - STEP BY STEP GUIDE

### Prerequisites (Mga Kailangan)
- ✅ PythonAnywhere Free Tier Account (gawa muna ito: https://www.pythonanywhere.com/registration/register/beginner/)
- ✅ GitHub Account (gawa din ito kung wala ka pa: https://github.com/signup)
- ✅ Git installed sa computer mo (download: https://git-scm.com/downloads)

---

## 📋 PART 1: I-PUSH ANG PROJECT SA GITHUB

### Step 1: Gawa ng GitHub Repository
1. Go to https://github.com/new
2. Repository name: `scholar-ng-bayan` (or any name you want)
3. Description: "Scholar ng Bayan Scholarship Management System"
4. Set to **Public** or **Private** (Public is recommended for free tier)
5. **HUWAG** i-check ang "Add a README file"
6. Click **"Create repository"**

### Step 2: I-push ang Project mo sa GitHub
Open terminal/PowerShell sa project folder mo at i-run ito one by one:

```bash
# Initialize git (kung wala pa)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - Scholar ng Bayan v3.5"

# Add GitHub repository (PALITAN MO ang <username> ng GitHub username mo)
git remote add origin https://github.com/<username>/scholar-ng-bayan.git

# Push to GitHub
git branch -M main
git push -u origin main
```

**IMPORTANT:** Kapag nag-error sa `git push`, lagyan mo ng personal access token. Gawa nito:
- Go to: https://github.com/settings/tokens
- Click "Generate new token (classic)"
- Select scopes: ✅ repo (all checkboxes under repo)
- Copy the token
- Use this when pushing: `git push https://<token>@github.com/<username>/scholar-ng-bayan.git main`

---

## 📋 PART 2: I-DEPLOY SA PYTHONANYWHERE

### Step 3: Login sa PythonAnywhere
1. Go to https://www.pythonanywhere.com/login/
2. Login gamit ang account mo
3. Punta sa **Dashboard**

### Step 4: Open Bash Console
1. Sa Dashboard, click **"$ Bash"** under "New console"
2. Mag-open ang terminal/console

### Step 5: Clone ang GitHub Repository mo
Sa Bash console, i-type ito (PALITAN ang `<username>` at repository name kung iba):

```bash
# Check kung saan ka nandito (dapat /home/<username>)
pwd

# Clone your repository
git clone https://github.com/<username>/scholar-ng-bayan.git scholar_system_v3.4.1

# Enter the directory
cd scholar_system_v3.4.1

# Verify files
ls -la
```

**Kung PRIVATE ang repository mo:**
```bash
# Gamitin ang personal access token
git clone https://<your-github-token>@github.com/<username>/scholar-ng-bayan.git scholar_system_v3.4.1
```

### Step 6: Setup Virtual Environment
Sa same Bash console:

```bash
# Create virtual environment with Python 3.10
mkvirtualenv --python=/usr/bin/python3.10 scholarenv

# Activate (dapat makita mo ang (scholarenv) sa unahan)
workon scholarenv

# Upgrade pip
pip install --upgrade pip
```

### Step 7: Install Dependencies
```bash
# Make sure naka-activate ang scholarenv
workon scholarenv

# Install from requirements.txt (pero may mga babaguhin tayo)
# Install core packages first
pip install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Flask-Login==0.6.3
pip install Flask-WTF==1.1.1 Werkzeug==2.3.7 WTForms==3.0.1
pip install Pillow==10.0.0 python-dotenv==1.0.0 qrcode==7.4.2
pip install Flask-SocketIO==5.3.6 email-validator==2.0.0
pip install reportlab==4.4.4 openpyxl==3.1.5
pip install python-dateutil==2.8.2 python-socketio==5.9.0
pip install Flask-Limiter==4.0.0 Flask-Caching==2.3.1

# SKIP these (hindi magwo-work sa free tier):
# - opencv-python-headless (needs system libs)
# - pyzbar (needs libzbar)
# - gunicorn (PythonAnywhere uses its own server)
```

**IMPORTANT:** Ang QR scanning will work CLIENT-SIDE pa rin (sa browser), hindi lang server-side.

### Step 8: Create Required Directories
```bash
# Make sure nasa project directory ka
cd ~/scholar_system_v3.4.1

# Create upload directories
mkdir -p static/uploads/profiles
mkdir -p static/uploads/documents
mkdir -p static/uploads/qr_codes
mkdir -p static/uploads/grades

# Set permissions
chmod -R 755 static/uploads
```

### Step 9: Create .env File
```bash
# Create .env file
nano .env
```

I-type ito sa nano editor (press Ctrl+O to save, Ctrl+X to exit):
```
SECRET_KEY=your-super-secret-key-here-change-this-to-random-string
DATABASE_URL=sqlite:///scholar_system.db
FLASK_ENV=production
DEBUG=False
```

**IMPORTANT:** PALITAN ang `SECRET_KEY` to something random! Example:
```
SECRET_KEY=7k9mP2xQ5wR8tY1uI3oP6aS9dF2gH5jK8lZ1xC4vB7nM0
```

### Step 10: Initialize Database
```bash
# Make sure nasa project directory ka at active ang virtualenv
workon scholarenv
cd ~/scholar_system_v3.4.1

# Run Python
python3
```

Sa Python prompt, i-type ito:
```python
from app import app, db
with app.app_context():
    db.create_all()
    print("✅ Database created successfully!")
exit()
```

### Step 11: Setup Web App sa PythonAnywhere

1. **Go to PythonAnywhere Dashboard**
2. Click **"Web"** tab sa top menu
3. Click **"Add a new web app"**
4. Choose your domain: `<username>.pythonanywhere.com`
5. Click **"Next"**
6. Select **"Manual configuration"** (huwag Flask preset)
7. Select **Python 3.10**
8. Click **"Next"**

### Step 12: Configure WSGI File

Sa Web tab:
1. Scroll down to **"Code"** section
2. Click ang WSGI configuration file link (usually `/var/www/<username>_pythonanywhere_com_wsgi.py`)
3. **DELETE** all existing code
4. PASTE this code (PALITAN ang `<username>` ng PythonAnywhere username mo):

```python
import sys
import os

# Add project directory to path
project_home = '/home/<username>/scholar_system_v3.4.1'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Load environment variables
from dotenv import load_dotenv
project_folder = os.path.expanduser(project_home)
load_dotenv(os.path.join(project_folder, '.env'))

# Set production environment
os.environ['FLASK_ENV'] = 'production'

# Import Flask app
from app import app as application

# Production settings
application.config['DEBUG'] = False
```

5. Click **"Save"** (Ctrl+S)

### Step 13: Configure Virtual Environment Path

Sa Web tab, scroll to **"Virtualenv"** section:
1. Click **"Enter path to a virtualenv"**
2. I-type: `/home/<username>/.virtualenvs/scholarenv`
3. Click ✓ (check mark)
4. Dapat makita mo ang Python version at path

### Step 14: Configure Static Files

Sa Web tab, scroll to **"Static files"** section:
1. Click **"Enter URL"** 
   - URL: `/static/`
   - Directory: `/home/<username>/scholar_system_v3.4.1/static`
2. Click ✓ (check mark)

### Step 15: Reload Web App
1. Scroll to top ng Web tab
2. Click green button **"Reload <username>.pythonanywhere.com"**
3. Wait for reload (mga 5-10 seconds)

### Step 16: Test Your Deployment! 🎉

1. Click ang link: `https://<username>.pythonanywhere.com`
2. Dapat mag-load ang Scholar ng Bayan system
3. Default login:
   - Username: `admin`
   - Password: `admin123`

---

## 📋 PART 3: TROUBLESHOOTING (Kapag may problema)

### Problem: "Something went wrong" or Error 500
**Solution:**
1. Check error log:
   - Web tab → Click **"Error log"** link
2. Common issues:
   - Wrong path sa WSGI file
   - Hindi na-activate ang virtualenv
   - Missing dependencies

### Problem: "Module not found"
**Solution:**
```bash
workon scholarenv
cd ~/scholar_system_v3.4.1
pip install <missing-module>
# Then reload web app
```

### Problem: Static files (CSS/JS) hindi nag-load
**Solution:**
1. Check static files configuration sa Web tab
2. Path dapat exact: `/home/<username>/scholar_system_v3.4.1/static`

### Problem: Database error
**Solution:**
```bash
cd ~/scholar_system_v3.4.1
rm scholar_system.db  # Delete old DB
python3
>>> from app import app, db
>>> with app.app_context():
...     db.create_all()
>>> exit()
```

### Problem: Camera/QR Scanner hindi gumagana
**Expected:** Camera needs HTTPS (paid tier only)
**Workaround:** Use manual QR entry or upload QR image

---

## 📋 PART 4: PAG MAY UPDATES SA CODE

Kapag nag-update ka ng code sa local computer mo:

### Update Process:
```bash
# Sa local computer mo:
git add .
git commit -m "Description ng changes"
git push origin main

# Sa PythonAnywhere Bash console:
cd ~/scholar_system_v3.4.1
git pull origin main

# Kung may new dependencies:
workon scholarenv
pip install -r requirements.txt

# Reload web app (sa Web tab, click Reload button)
```

---

## 🔒 SECURITY REMINDERS (IMPORTANTE!)

After deployment:
- [ ] **CHANGE ADMIN PASSWORD** immediately!
- [ ] Update `SECRET_KEY` sa .env to random string
- [ ] Set `DEBUG=False` (already done sa guide)
- [ ] Regular backup ng database

### Backup Database:
```bash
cd ~/scholar_system_v3.4.1
cp scholar_system.db backups/scholar_system_$(date +%Y%m%d).db
```

---

## 📱 NEXT STEPS

1. ✅ Login as admin
2. ✅ Change admin password
3. ✅ Create test scholar account
4. ✅ Test application submission
5. ✅ Upload test documents
6. ✅ Test announcements
7. ✅ Test group chat
8. ✅ Share link with users!

---

**🎊 CONGRATULATIONS! Deployed na ang Scholar ng Bayan system mo! 🎊**

**Your live site:** `https://<username>.pythonanywhere.com`

---

## ORIGINAL DEPLOYMENT GUIDE (Alternative Methods)

### Prerequisites (Original)
- PythonAnywhere Free Tier Account
- Git repository (optional)

### Step 1: Upload Files
1. Upload all project files to PythonAnywhere via:
   - File browser upload
   - Git clone: `git clone <your-repo-url>`
   - Or zip upload and extract

### Step 2: Setup Virtual Environment
```bash
# Navigate to project directory
cd ~/scholar_system_v3.4.1

# Create virtual environment
mkvirtualenv --python=/usr/bin/python3.10 scholarenv

# Activate environment
workon scholarenv

# Install requirements (without problematic packages)
pip install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Flask-Login==0.6.3 Flask-WTF==1.1.1
pip install Werkzeug==2.3.7 Pillow==10.0.0 python-dotenv==1.0.0 qrcode==7.4.2
pip install Flask-SocketIO==5.3.6 email-validator==2.0.0
pip install reportlab==4.4.4 openpyxl==3.1.5
pip install WTForms==3.0.1 python-dateutil==2.8.2

# Skip opencv-python and pyzbar (require system libraries)
# System will work without QR scanning from server-side
```

### Step 3: Database Setup
```bash
# In Python console or bash
workon scholarenv
cd ~/scholar_system_v3.4.1
python3

>>> from app import app, db
>>> with app.app_context():
...     db.create_all()
...     print("Database created!")
>>> exit()
```

### Step 4: Configure WSGI File
Create `/var/www/<username>_pythonanywhere_com_wsgi.py`:

```python
import sys
import os

# Add your project directory
project_home = '/home/<username>/scholar_system_v3.4.1'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Set environment variables
os.environ['FLASK_ENV'] = 'production'
os.environ['SECRET_KEY'] = 'your-secret-key-here-change-this'

# Import Flask app
from app import app as application

# Disable debug in production
application.config['DEBUG'] = False
```

### Step 5: Static Files
In Web tab:
- URL: `/static/`
- Directory: `/home/<username>/scholar_system_v3.4.1/static`

### Step 6: Upload Directories
Create these directories with write permissions:
```bash
mkdir -p static/uploads/profiles
mkdir -p static/uploads/documents
mkdir -p static/uploads/qr_codes
mkdir -p static/uploads/grades
chmod 755 static/uploads/*
```

### Step 7: Environment Variables
Create `.env` file:
```
SECRET_KEY=your-secret-key-here-change-this
DATABASE_URL=sqlite:///scholar_system.db
FLASK_ENV=production
```

### Optimizations for Free Tier

#### 1. Memory Usage
- SimpleCache instead of Redis
- Limited concurrent requests (200/hour)
- Optimized image processing (max 1200px)
- No video processing

#### 2. CPU Usage
- Reduced QR scan attempts
- Lower frame rates for camera (15 FPS)
- File size limits (5MB)

#### 3. Database
- SQLite (included, no MySQL needed)
- Automatic cleanup of old sessions

### Known Limitations on Free Tier
1. **No camera access** - HTTP only, camera requires HTTPS
   - Use manual QR entry instead
   - Or upload QR image
   
2. **No pyzbar/opencv** - System libraries not available
   - Client-side QR scanning works (jsQR)
   - Server-side scanning disabled gracefully

3. **CPU time limits** - 100 seconds/day
   - Optimized to use minimal CPU
   - Image resizing before processing

### Testing After Deployment
1. Visit: `https://<username>.pythonanywhere.com`
2. Login: `admin` / `admin123`
3. Test:
   - ✅ User registration
   - ✅ Application submission
   - ✅ Document upload
   - ✅ Manual QR entry (camera won't work on HTTP)
   - ✅ Payout processing via upload/manual
   - ✅ Group chat
   - ✅ Announcements

### Troubleshooting

#### Error: "Application not found"
```bash
# Check WSGI configuration
# Ensure path is correct
```

#### Error: "Permission denied"
```bash
# Fix upload directory permissions
chmod -R 755 static/uploads
```

#### Error: "Module not found"
```bash
# Reinstall in virtual environment
workon scholarenv
pip install -r requirements.txt
```

#### Database locked
```bash
# Check file permissions
chmod 644 scholar_system.db
```

### Performance Tips
1. Enable caching in Web tab
2. Use CloudFlare (free tier) for CDN
3. Compress images before upload
4. Regular database cleanup

### Security Checklist
- [ ] Change default admin password
- [ ] Update SECRET_KEY in .env
- [ ] Set DEBUG=False in production
- [ ] Validate all file uploads
- [ ] Enable CSRF protection (already configured)
- [ ] Regular backups of database

### Backup Strategy
```bash
# Backup database
cp scholar_system.db scholar_system_backup_$(date +%Y%m%d).db

# Backup uploads
tar -czf uploads_backup_$(date +%Y%m%d).tar.gz static/uploads/
```

### Upgrade Path
Free Tier → Hacker Tier benefits:
- MySQL database
- More CPU time
- Always-on web app
- SSH access
- Custom domains

---

## Quick Start Commands
```bash
# 1. Clone/Upload
cd ~
git clone <repo-url> scholar_system_v3.4.1

# 2. Setup
mkvirtualenv --python=/usr/bin/python3.10 scholarenv
workon scholarenv
pip install -r requirements.txt

# 3. Initialize
python3
>>> from app import app, db
>>> with app.app_context():
...     db.create_all()

# 4. Configure WSGI and reload
# Done via PythonAnywhere Web tab

# 5. Access
# https://<username>.pythonanywhere.com
```

---

**System Version:** 3.5  
**Last Updated:** November 2024  
**Support:** Contact system administrator
