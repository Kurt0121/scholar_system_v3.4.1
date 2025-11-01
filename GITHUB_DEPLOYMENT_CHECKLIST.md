# 📋 GITHUB to PYTHONANYWHERE - QUICK CHECKLIST

## ✅ PRE-DEPLOYMENT CHECKLIST

- [ ] PythonAnywhere account created
- [ ] GitHub account created  
- [ ] Git installed on computer
- [ ] Project code ready

---

## 📤 PART 1: PUSH TO GITHUB (5-10 minutes)

### Commands to Run (PowerShell/Terminal):
```bash
cd c:\Users\Admin\Desktop\scholar_system_v3.4.1

# Initialize and push
git init
git add .
git commit -m "Initial commit - Scholar ng Bayan v3.5"
git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/scholar-ng-bayan.git
git branch -M main
git push -u origin main
```

**⚠️ May error sa push?** Need mo ng Personal Access Token:
1. https://github.com/settings/tokens
2. Generate new token (classic)
3. Check "repo" scope
4. Copy token
5. Use: `git push https://<TOKEN>@github.com/<USERNAME>/scholar-ng-bayan.git main`

---

## 🚀 PART 2: DEPLOY TO PYTHONANYWHERE (15-20 minutes)

### A. Setup & Clone (5 min)
- [ ] Login to https://www.pythonanywhere.com
- [ ] Open Bash console
- [ ] Run: `git clone https://github.com/<USERNAME>/scholar-ng-bayan.git scholar_system_v3.4.1`
- [ ] Run: `cd scholar_system_v3.4.1`

### B. Virtual Environment (3 min)
- [ ] Run: `mkvirtualenv --python=/usr/bin/python3.10 scholarenv`
- [ ] Run: `workon scholarenv`
- [ ] Run: `pip install --upgrade pip`

### C. Install Packages (5 min)
Copy-paste these commands:
```bash
workon scholarenv
pip install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Flask-Login==0.6.3
pip install Flask-WTF==1.1.1 Werkzeug==2.3.7 WTForms==3.0.1
pip install Pillow==10.0.0 python-dotenv==1.0.0 qrcode==7.4.2
pip install Flask-SocketIO==5.3.6 email-validator==2.0.0
pip install reportlab==4.4.4 openpyxl==3.1.5
pip install python-dateutil==2.8.2 python-socketio==5.9.0
pip install Flask-Limiter==4.0.0 Flask-Caching==2.3.1
```

### D. Create Directories (1 min)
```bash
mkdir -p static/uploads/{profiles,documents,qr_codes,grades}
chmod -R 755 static/uploads
```

### E. Create .env File (2 min)
```bash
nano .env
```
Paste this (then Ctrl+O, Enter, Ctrl+X):
```
SECRET_KEY=CHANGE_THIS_TO_RANDOM_STRING_123456789
DATABASE_URL=sqlite:///scholar_system.db
FLASK_ENV=production
DEBUG=False
```

### F. Initialize Database (2 min)
```bash
python3
```
Then type:
```python
from app import app, db
with app.app_context():
    db.create_all()
    print("✅ Database created!")
exit()
```

### G. Configure Web App (5 min)

#### Go to Web Tab:
- [ ] Click "Add a new web app"
- [ ] Choose domain: `<username>.pythonanywhere.com`
- [ ] Select "Manual configuration"
- [ ] Select "Python 3.10"

#### Edit WSGI File:
- [ ] Click WSGI configuration file link
- [ ] Delete all content
- [ ] Paste this (REPLACE `<username>` with your PythonAnywhere username):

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
- [ ] Save (Ctrl+S)

#### Set Virtual Environment:
- [ ] Scroll to "Virtualenv" section
- [ ] Enter: `/home/<username>/.virtualenvs/scholarenv`
- [ ] Click checkmark

#### Configure Static Files:
- [ ] Scroll to "Static files"
- [ ] URL: `/static/`
- [ ] Directory: `/home/<username>/scholar_system_v3.4.1/static`
- [ ] Click checkmark

#### Launch!
- [ ] Click green "Reload" button
- [ ] Wait 5-10 seconds
- [ ] Click your site link: `https://<username>.pythonanywhere.com`

---

## 🎉 POST-DEPLOYMENT (5 min)

### Test Your Site:
- [ ] Site loads successfully
- [ ] Login with: `admin` / `admin123`
- [ ] Change admin password immediately!
- [ ] Test creating a user
- [ ] Test uploading a document
- [ ] Test announcements

### Security Tasks:
- [ ] Changed admin password ✓
- [ ] Updated SECRET_KEY in .env ✓
- [ ] Verified DEBUG=False ✓

---

## 🔄 UPDATING CODE LATER

### When you make changes:

**On your computer:**
```bash
git add .
git commit -m "Describe your changes"
git push origin main
```

**On PythonAnywhere Bash:**
```bash
cd ~/scholar_system_v3.4.1
git pull origin main
workon scholarenv
pip install -r requirements.txt  # if new packages added
# Then reload web app via Web tab
```

---

## 🆘 COMMON PROBLEMS

### Error 500 - Check error log
Web tab → Error log link

### Module not found
```bash
workon scholarenv
pip install <module-name>
```

### Database error
```bash
cd ~/scholar_system_v3.4.1
rm scholar_system.db
python3
>>> from app import app, db
>>> with app.app_context(): db.create_all()
```

### CSS/JS not loading
Check static files path: `/home/<username>/scholar_system_v3.4.1/static`

---

## 📞 NEED HELP?

1. Check PYTHONANYWHERE_DEPLOYMENT.md for detailed instructions
2. Check PythonAnywhere error logs
3. Check PythonAnywhere forums: https://www.pythonanywhere.com/forums/

---

**Total Time:** ~30-40 minutes
**Difficulty:** Beginner-Friendly
**Cost:** FREE (PythonAnywhere free tier)

**YOUR SITE:** `https://<username>.pythonanywhere.com`
