# 🚀 STEP-BY-STEP DEPLOYMENT GUIDE
## Mula sa GitHub Upload hanggang Live Website

---

## 📌 PART 1: I-UPLOAD SA GITHUB

### Step 1.1: Create GitHub Account (kung wala ka pa)

1. Go to **https://github.com**
2. Click **"Sign up"**
3. Enter email, password, username
4. Verify email
5. Login sa GitHub

---

### Step 1.2: Create New Repository

1. Pag naka-login ka na, click yung **"+"** button sa taas-kanan
2. Click **"New repository"**
3. Fill in the details:
   - **Repository name:** `scholar-system` (or kahit anong gusto mo)
   - **Description:** `Scholar ng Bayan Scholarship Management System`
   - **Public** o **Private:** Choose **Public** (para free)
   - ❌ **HUWAG** i-check yung "Add a README file"
   - ❌ **HUWAG** lagyan ng .gitignore or license (meron ka na)
4. Click **"Create repository"**

---

### Step 1.3: Upload Files via GitHub Website

**Kung hindi ka pamilyar sa Git command line, gawin mo to:**

1. Sa newly created repo, makikita mo yung page na may instructions
2. Scroll down, may nakikita ka na **"uploading an existing file"** link
3. Click yun
4. **Drag and drop** lahat ng files mo sa folder mo:
   ```
   IMPORTANT: I-select LAHAT ng files EXCEPT:
   - __pycache__ folder
   - *.pyc files
   - scholar_ng_bayan.db (your database - huwag i-upload)
   - venv/ folder (kung meron)
   - instance/ folder
   ```

5. O kaya click **"choose your files"** tapos select lahat
6. Wait lang habang nag-upload (mga 1-2 minutes)
7. Sa baba, may **"Commit changes"** section
8. Type: `Initial commit - Scholar ng Bayan System`
9. Click **"Commit changes"**

**✅ TAPOS NA! Naka-upload na files mo sa GitHub!**

---

### Step 1.4: ALTERNATIVE - Using Git Command Line (Advanced)

**Kung comfortable ka sa terminal:**

```bash
# 1. Open Command Prompt or PowerShell
# 2. Go to your project folder
cd C:\Users\Admin\Desktop\scholar_system_v3.4.1

# 3. Initialize Git
git init

# 4. Add all files
git add .

# 5. Commit
git commit -m "Initial commit - Scholar ng Bayan System"

# 6. Add remote (copy from your GitHub repo page)
git remote add origin https://github.com/YOUR_USERNAME/scholar-system.git

# 7. Push to GitHub
git branch -M main
git push -u origin main
```

Tatanungin ka ng username at password:
- Username: Your GitHub username
- Password: **HINDI yung password mo!** Kailangan **Personal Access Token**

**Paano gumawa ng Token:**
1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token
3. Select "repo" scope
4. Copy yung token (save it!)
5. Use that token as password

---

## 📌 PART 2: DEPLOY SA PYTHONANYWHERE

### Step 2.1: Create PythonAnywhere Account

1. Go to **https://www.pythonanywhere.com/**
2. Click **"Start running Python online in less than a minute"**
3. Click **"Create a Beginner account"** (FREE forever!)
4. Fill in:
   - **Username:** (Ito yung magiging URL mo: username.pythonanywhere.com)
   - **Email:** Your email
   - **Password:** Choose strong password
5. Verify email
6. Login

**✅ May account ka na!**

---

### Step 2.2: Open Bash Console

1. Pagka-login, nasa Dashboard ka na
2. Sa taas, may tabs: Dashboard, Consoles, Files, Web, Tasks, Databases
3. Click **"Consoles"** tab
4. Under "Start a new console", click **"Bash"**
5. Mag-open yung black terminal window - ito yung gagamitin natin!

---

### Step 2.3: Clone Your GitHub Repository

Sa Bash console, type:

```bash
# 1. Clone your repository
git clone https://github.com/YOUR_USERNAME/scholar-system.git

# IMPORTANT: Replace YOUR_USERNAME with your actual GitHub username!
# Example: git clone https://github.com/juandelacruz/scholar-system.git
```

Mag-aappear yung files:
```
Cloning into 'scholar-system'...
remote: Enumerating objects...
...
done.
```

```bash
# 2. Go inside the folder
cd scholar-system

# 3. Check kung nandoon yung files
ls -la
```

Dapat makikita mo yung:
- app.py
- models.py
- config.py
- templates/
- static/
- atbp.

**✅ Na-download mo na yung code sa PythonAnywhere!**

---

### Step 2.4: Create Virtual Environment

```bash
# 1. Make sure nandito ka pa rin sa folder
pwd
# Should show: /home/yourusername/scholar-system

# 2. Create virtual environment
python3.10 -m venv venv

# 3. Activate it
source venv/bin/activate

# Should see (venv) sa left side ng prompt:
# (venv) 12:34 ~/scholar-system $
```

**✅ Virtual environment created!**

---

### Step 2.5: Install Python Packages

```bash
# Make sure (venv) is showing!

# Install packages
pip install --upgrade pip
pip install -r requirements_production.txt
```

⏱️ **Maghintay lang ng 2-3 minutes** habang nag-install.

Makikita mo:
```
Installing collected packages: ...
Successfully installed Flask-3.0.0 ...
```

**Kung may ERROR sa pyzbar:**
```
ERROR: Failed building wheel for pyzbar
```
**OK lang yan!** The system will still work without QR scanning.

**✅ Packages installed!**

---

### Step 2.6: Create Folders for Uploads

```bash
# Make sure nandito ka pa sa project folder with (venv)

# Create upload folders
mkdir -p static/uploads/profiles
mkdir -p static/uploads/documents
mkdir -p static/uploads/attachments

# Set permissions
chmod 755 static/uploads -R
```

**✅ Upload folders ready!**

---

### Step 2.7: Initialize Database

```bash
# Make sure (venv) is activated!

# Initialize database
python init_db.py
```

Makikita mo:
```
Creating database...
Database created successfully!
```

**✅ Database created!**

---

### Step 2.8: Create Admin Account

```bash
# Open Python shell
python

# Inside Python shell, type line by line:
```

```python
from app import app, db
from models import User
from werkzeug.security import generate_password_hash

with app.app_context():
    admin = User(
        username='admin',
        email='shecares001@gmail.com',
        password_hash=generate_password_hash('Admin123!'),
        first_name='Admin',
        last_name='She Cares',
        role='super_admin',
        is_active=True
    )
    db.session.add(admin)
    db.session.commit()
    print("Admin created!")

# Exit Python
exit()
```

Dapat nakita mo: `Admin created!`

**✅ Admin account ready!**
- Username: `admin`
- Password: `Admin123!`

---

### Step 2.9: Setup Web App

1. Click **"Web"** tab sa taas
2. Click **"Add a new web app"**
3. Click **"Next"** (ignore the domain message)
4. Choose **"Manual configuration"** (HUWAG Flask!)
5. Choose **"Python 3.10"**
6. Click **"Next"**

Makikita mo yung configuration page.

**✅ Web app created!**

---

### Step 2.10: Configure WSGI File

1. Sa Web tab, scroll down
2. Find **"Code:"** section
3. Click yung blue link na **"WSGI configuration file"**
   - Mag-open yung text editor

4. **DELETE LAHAT** ng nakasulat doon
5. Copy-paste this (CHANGE THE USERNAME!):

```python
import sys
import os

# IMPORTANT: Replace 'yourusername' with YOUR actual username! (3 times!)
project_home = '/home/yourusername/scholar-system'
if project_home not in sys.path:
    sys.path = [project_home] + sys.path

# Set database path
os.environ['DATABASE_URL'] = 'sqlite:////home/yourusename/scholar-system/scholar_ng_bayan.db'

# Import Flask app
from app import app as application
```

**IMPORTANT CHANGES:**
- Line 4: Replace `yourusername` with YOUR PythonAnywhere username
- Line 9: Replace `yourusername` with YOUR PythonAnywhere username

**Example kung ang username mo ay "juancruz":**
```python
project_home = '/home/juancruz/scholar-system'
os.environ['DATABASE_URL'] = 'sqlite:////home/juancruz/scholar-system/scholar_ng_bayan.db'
```

6. Click **"Save"** button sa taas-kanan

**✅ WSGI configured!**

---

### Step 2.11: Set Virtual Environment Path

1. Go back to **Web** tab
2. Scroll down to **"Virtualenv"** section
3. Click **"Enter path to a virtualenv, if desired"**
4. Enter (CHANGE USERNAME!):
   ```
   /home/yourusername/scholar-system/venv
   ```
   Example: `/home/juancruz/scholar-system/venv`

5. Press Enter

Dapat mag-show na yung checkmark ✅

**✅ Virtualenv linked!**

---

### Step 2.12: Configure Static Files

1. Still sa Web tab
2. Scroll down to **"Static files"** section
3. Click **"Enter URL"** button

**First mapping:**
- **URL:** `/static`
- **Directory:** `/home/yourusername/scholar-system/static`
  (CHANGE yourusername!)
  
Example: `/home/juancruz/scholar-system/static`

4. Click ✅ checkmark

**✅ Static files configured!**

---

### Step 2.13: Set Environment Variables (Optional pero Recommended)

1. Scroll down to **"Environment variables"** section (sa Web tab pa rin)
2. Click **"Add a new environment variable"**

**Add these one by one:**

| Name | Value |
|------|-------|
| `SECRET_KEY` | `your-random-secret-key-here-change-this-123456` |
| `FLASK_ENV` | `production` |

**Para sa SECRET_KEY, generate random string:**
- Buksan yung Bash console ulit
- Type:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```
- Copy yung output, yan yung gamitin mo

**✅ Environment variables set!**

---

### Step 2.14: LAUNCH YOUR WEBSITE! 🚀

1. Scroll to the top ng Web tab
2. Find yung **BIG GREEN BUTTON** na **"Reload yourusername.pythonanywhere.com"**
3. **CLICK IT!**

Wait for 5-10 seconds...

4. Click yung link: **`http://yourusername.pythonanywhere.com`**

**🎉 DAPAT LUMABAS NA YUNG WEBSITE MO!**

---

## 🎊 CONGRATULATIONS!

### Your website is now LIVE! 🌐

**URL:** `https://yourusername.pythonanywhere.com`

### Login Credentials:
- **Username:** `admin`
- **Password:** `Admin123!`

---

## ✅ TESTING CHECKLIST

Test these features:

- [ ] Homepage loads
- [ ] Login works (admin / Admin123!)
- [ ] Dashboard shows
- [ ] Can create announcement
- [ ] Can view users
- [ ] Support system works
- [ ] Messages work

---

## 🔄 PAANO MAG-UPDATE NG CODE LATER

**Kung may changes ka sa code:**

### Method 1: Via GitHub (Recommended)

**Sa computer mo:**
```bash
git add .
git commit -m "Updated features"
git push
```

**Sa PythonAnywhere Bash console:**
```bash
cd ~/scholar-system
source venv/bin/activate
git pull
# Then click Reload sa Web tab
```

### Method 2: Direct Edit

1. Go to **Files** tab sa PythonAnywhere
2. Navigate to your file
3. Click to edit
4. Save
5. Go to Web tab → Click **Reload**

---

## ⚠️ TROUBLESHOOTING

### 1. Website shows "Something went wrong"

**Check error logs:**
1. Web tab → Click **"Error log"** link
2. Read the last few lines
3. Usually may import error or path issue

**Common fix:**
```bash
cd ~/scholar-system
source venv/bin/activate
pip install -r requirements_production.txt
```
Then Reload sa Web tab.

---

### 2. "ModuleNotFoundError"

**Missing package:**
```bash
cd ~/scholar-system
source venv/bin/activate
pip install <missing-package-name>
```
Then Reload.

---

### 3. Database Error

**Recreate database:**
```bash
cd ~/scholar-system
source venv/bin/activate
rm scholar_ng_bayan.db  # Delete old
python init_db.py  # Create new
```

Then create admin account again (Step 2.8).

---

### 4. Static files not loading (no CSS)

**Check static files mapping:**
1. Web tab → Static files section
2. Make sure:
   - URL: `/static`
   - Directory: `/home/yourusername/scholar-system/static`
3. Reload

---

### 5. Upload files not working

**Fix permissions:**
```bash
cd ~/scholar-system
mkdir -p static/uploads/profiles
mkdir -p static/uploads/documents
mkdir -p static/uploads/attachments
chmod 755 static/uploads -R
```
Then Reload.

---

## 📞 NEED HELP?

### Check these first:
1. ✅ Username changed in WSGI file?
2. ✅ Virtualenv path correct?
3. ✅ Static files configured?
4. ✅ Database exists?
5. ✅ Clicked Reload button?

### Still not working?

**Copy the error from Error log and:**
- Check PythonAnywhere forums: https://www.pythonanywhere.com/forums/
- Or read the full DEPLOYMENT_GUIDE.md

---

## 🎓 TIPS

### Security:
- ✅ Change admin password after first login!
- ✅ Use strong SECRET_KEY
- ✅ Regular backups

### Performance:
- Free tier: 100 seconds CPU/day
- Enough for 100-200 users/day
- Upgrade kung kulang na

### Backup:
```bash
# Every week:
cd ~/scholar-system
cp scholar_ng_bayan.db backup_$(date +%Y%m%d).db
```

---

## 🌟 YOU DID IT!

**Your scholarship system is now LIVE on the internet!** 🎉

Share your URL with users:
`https://yourusername.pythonanywhere.com`

**Good luck with your scholarship program! 🎓**

---

*Made with ❤️ for She Cares Foundation*
