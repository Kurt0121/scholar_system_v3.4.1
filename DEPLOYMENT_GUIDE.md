# 🚀 PythonAnywhere Deployment Guide
## Scholar ng Bayan Scholarship System

---

## 📋 Pre-Deployment Checklist

### 1. Create PythonAnywhere Account
- Go to https://www.pythonanywhere.com/
- Sign up for FREE account
- Username will be your subdomain: `yourusername.pythonanywhere.com`

---

## 🔧 Step-by-Step Deployment

### Step 1: Upload Your Files

**Option A: Using GitHub (Recommended)**
1. Create GitHub repository
2. Push your code to GitHub
3. In PythonAnywhere Bash console:
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
```

**Option B: Direct Upload**
1. Go to PythonAnywhere "Files" tab
2. Create folder: `/home/yourusername/scholar_system`
3. Upload all files manually

---

### Step 2: Install Dependencies

1. Go to PythonAnywhere **Consoles** tab
2. Start a new **Bash console**
3. Run these commands:

```bash
cd ~/scholar_system_v3.4.1

# Create virtual environment
python3.10 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

**Note:** If pyzbar fails (QR scanning), it's okay. The system will work without it.

---

### Step 3: Initialize Database

Still in the Bash console:

```bash
# Make sure you're in the project folder with venv activated
source venv/bin/activate

# Initialize database
python init_db.py

# OR add support tables if database already exists
python add_support_tables.py
```

---

### Step 4: Configure Web App

1. Go to **Web** tab in PythonAnywhere
2. Click **"Add a new web app"**
3. Choose **Manual configuration**
4. Select **Python 3.10**

---

### Step 5: Configure WSGI File

1. In the **Web** tab, find **WSGI configuration file** link
2. Click it to edit
3. **DELETE everything** and paste this:

```python
import sys
import os

# Add your project directory to the sys.path
project_home = '/home/YOURUSERNAME/scholar_system_v3.4.1'
if project_home not in sys.path:
    sys.path = [project_home] + sys.path

# Set environment variables
os.environ['DATABASE_URL'] = 'sqlite:////home/YOURUSERNAME/scholar_system_v3.4.1/scholar_ng_bayan.db'

# Import Flask app
from app import app as application
```

**IMPORTANT:** Replace `YOURUSERNAME` with your actual PythonAnywhere username!

4. Click **Save**

---

### Step 6: Set Virtual Environment Path

1. Still in **Web** tab
2. Find **Virtualenv** section
3. Enter the path: `/home/YOURUSERNAME/scholar_system_v3.4.1/venv`
4. Replace `YOURUSERNAME` with your username

---

### Step 7: Configure Static Files

In the **Web** tab, scroll to **Static files** section:

Add these mappings:

| URL | Directory |
|-----|-----------|
| `/static` | `/home/YOURUSERNAME/scholar_system_v3.4.1/static` |

---

### Step 8: Set Environment Variables (Optional)

If you want to use environment variables:

1. In **Web** tab, scroll to **Environment variables**
2. Add:
```
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=shecares001@gmail.com
SMTP_PASSWORD=zqkp muhb svmi qkby
SECRET_KEY=your-secret-key-here-change-this
```

---

### Step 9: Reload and Test

1. Click the big green **"Reload"** button in Web tab
2. Visit: `https://YOURUSERNAME.pythonanywhere.com`
3. Test login, registration, etc.

---

## 🔍 Troubleshooting

### Error: "Something went wrong"

**Check Error Logs:**
1. Go to **Web** tab
2. Click **Error log** link
3. Look at the last few lines

**Common Issues:**

**1. Import Error**
```bash
# In Bash console:
source ~/scholar_system_v3.4.1/venv/bin/activate
pip install -r requirements.txt
```

**2. Database Error**
```bash
# Check database path permissions
ls -la ~/scholar_system_v3.4.1/*.db

# If missing, recreate:
python init_db.py
```

**3. File Upload Errors**
```bash
# Create upload folders
mkdir -p ~/scholar_system_v3.4.1/static/uploads/profiles
mkdir -p ~/scholar_system_v3.4.1/static/uploads/documents
mkdir -p ~/scholar_system_v3.4.1/static/uploads/attachments
chmod 755 ~/scholar_system_v3.4.1/static/uploads -R
```

---

## 🔒 Security for Production

After deployment, update these:

### 1. Change Secret Key
In `config.py` or environment variable:
```python
SECRET_KEY = 'generate-a-long-random-string-here'
```

Generate one in Python:
```python
import secrets
print(secrets.token_hex(32))
```

### 2. Enable HTTPS Cookie
In `config.py`:
```python
REMEMBER_COOKIE_SECURE = True  # Since PythonAnywhere has HTTPS
```

### 3. Update Email Settings
Make sure your Gmail app password is set in environment variables, not hardcoded.

---

## 📱 Post-Deployment Tasks

### 1. Create Admin Account
```bash
# In Bash console
source venv/bin/activate
python

# In Python shell:
from app import app, db
from models import User
from werkzeug.security import generate_password_hash

with app.app_context():
    admin = User(
        username='admin',
        email='shecares001@gmail.com',
        password_hash=generate_password_hash('YourStrongPassword123'),
        first_name='Admin',
        last_name='User',
        role='super_admin',
        is_active=True
    )
    db.session.add(admin)
    db.session.commit()
    print("Admin created!")
```

### 2. Test All Features
- ✅ Registration
- ✅ Login with "Remember Me"
- ✅ Application submission
- ✅ File uploads
- ✅ Support system
- ✅ Admin dashboard
- ✅ Email notifications

---

## 🆙 Updating Your App

When you make changes:

```bash
# In Bash console
cd ~/scholar_system_v3.4.1

# If using Git:
git pull origin main

# If manual changes:
# Just edit files in Files tab

# Then reload:
# Go to Web tab → Click Reload button
```

---

## 💾 Database Backup

**Regular Backups:**

```bash
# In Bash console
cd ~/scholar_system_v3.4.1
cp scholar_ng_bayan.db scholar_ng_bayan_backup_$(date +%Y%m%d).db
```

**Download Backup:**
1. Go to **Files** tab
2. Navigate to your project folder
3. Right-click database file → Download

---

## 📊 Monitoring

### Check Application Logs
1. **Web** tab → **Error log**
2. **Web** tab → **Server log**

### View Database
```bash
# In Bash console
cd ~/scholar_system_v3.4.1
sqlite3 scholar_ng_bayan.db

# In SQLite:
.tables
SELECT * FROM user LIMIT 5;
.quit
```

---

## 🌐 Custom Domain (Paid Feature)

If you upgrade to paid account:
1. Buy domain from Namecheap, GoDaddy, etc.
2. Add CNAME record pointing to `yourusername.pythonanywhere.com`
3. Configure in PythonAnywhere Web tab

---

## 📞 Support Resources

- **PythonAnywhere Help:** https://help.pythonanywhere.com/
- **Forums:** https://www.pythonanywhere.com/forums/
- **Status:** https://www.pythonanywhere.com/status/

---

## 🎉 You're Live!

Your scholarship system should now be accessible at:
**https://YOURUSERNAME.pythonanywhere.com**

Share this URL with your users! 🚀
