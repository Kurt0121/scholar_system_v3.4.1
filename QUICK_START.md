# ⚡ Quick Start Guide

## 🎯 Deploy to PythonAnywhere in 10 Minutes

---

## Step 1: Run Pre-deployment Check ✅

```bash
python prepare_deploy.py
```

This will check if everything is ready for deployment.

---

## Step 2: Create PythonAnywhere Account 🌐

1. Go to https://www.pythonanywhere.com/
2. Click **"Start running Python online in less than a minute"**
3. Choose **"Create a Beginner account"** (FREE)
4. Enter your details and sign up

Your URL will be: `https://YOURUSERNAME.pythonanywhere.com`

---

## Step 3: Upload Your Files 📤

### Option A: Using GitHub (Recommended)

**On Your Computer:**
```bash
# Initialize git (if not already done)
git init
git add .
git commit -m "Initial commit"

# Create GitHub repo and push
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

**On PythonAnywhere:**
1. Go to **Consoles** tab
2. Start **Bash console**
3. Run:
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
```

### Option B: Manual Upload

1. Go to **Files** tab in PythonAnywhere
2. Upload all your files to `/home/YOURUSERNAME/scholar_system_v3.4.1`

---

## Step 4: Setup Virtual Environment 🐍

In the **Bash console**:

```bash
cd ~/scholar_system_v3.4.1

# Create virtual environment
python3.10 -m venv venv

# Activate it
source venv/bin/activate

# Install packages
pip install -r requirements_production.txt
```

⏱️ This takes about 2-3 minutes.

---

## Step 5: Setup Database 🗄️

Still in Bash console:

```bash
# Make sure venv is activated
source venv/bin/activate

# Initialize database
python init_db.py
```

---

## Step 6: Create Web App 🌐

1. Go to **Web** tab
2. Click **"Add a new web app"**
3. Click **"Next"**
4. Choose **"Manual configuration"**
5. Select **Python 3.10**
6. Click **"Next"**

---

## Step 7: Configure WSGI 📝

1. In **Web** tab, click **WSGI configuration file** link
2. **Delete everything** in that file
3. Copy contents from your `wsgi.py` file
4. **Replace `YOURUSERNAME`** with your actual username (3 places!)
5. Click **Save**

---

## Step 8: Set Virtual Environment 🔧

1. In **Web** tab, find **Virtualenv** section
2. Enter: `/home/YOURUSERNAME/scholar_system_v3.4.1/venv`
3. Replace `YOURUSERNAME` with your actual username

---

## Step 9: Configure Static Files 📁

In **Web** tab, **Static files** section:

Click **"Enter URL"** and add:
- URL: `/static`
- Directory: `/home/YOURUSERNAME/scholar_system_v3.4.1/static`

(Replace `YOURUSERNAME`)

---

## Step 10: Launch! 🚀

1. Click the big green **"Reload"** button
2. Wait 5 seconds
3. Click your site URL: `https://YOURUSERNAME.pythonanywhere.com`

---

## 🎉 You're Live!

If you see your homepage, congratulations! 

### Create Admin Account

In Bash console:

```bash
cd ~/scholar_system_v3.4.1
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
        password_hash=generate_password_hash('Admin123!'),
        first_name='Admin',
        last_name='She Cares',
        role='super_admin',
        is_active=True
    )
    db.session.add(admin)
    db.session.commit()
    print("Admin created!")

exit()
```

Now login with:
- Username: `admin`
- Password: `Admin123!`

---

## ⚠️ Troubleshooting

### See blank page or error?

1. Check **Error log** in Web tab
2. Most common fix: Reload the app
3. If still broken, check logs and see full DEPLOYMENT_GUIDE.md

### Database error?

```bash
cd ~/scholar_system_v3.4.1
source venv/bin/activate
python init_db.py
```

Then reload your web app.

---

## 📚 Need More Help?

Read the complete **DEPLOYMENT_GUIDE.md** for detailed instructions and troubleshooting.

---

## 🔄 Update Your App Later

```bash
cd ~/scholar_system_v3.4.1
git pull  # if using GitHub
# Then click Reload in Web tab
```

---

**Good luck! 🍀**
