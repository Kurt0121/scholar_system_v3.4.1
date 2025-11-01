# 🇵🇭 GABAY SA PAG-DEPLOY - SCHOLAR NG BAYAN
## Mula GitHub Papuntang PythonAnywhere

---

## 🎯 ANO ANG KAILANGAN MO?

1. **Account sa PythonAnywhere** (libre lang!)
   - Puntahan: https://www.pythonanywhere.com/registration/register/beginner/
   - Mag-sign up gamit email mo

2. **Account sa GitHub** (libre din!)
   - Puntahan: https://github.com/signup
   - Mag-sign up

3. **Git sa computer mo**
   - Download: https://git-scm.com/downloads
   - I-install lang, sundin ang default settings

---

## 📚 BAHAGI 1: ILAGAY SA GITHUB ANG PROJECT

### Hakbang 1: Gumawa ng Repository sa GitHub

1. Mag-login sa GitHub
2. Puntahan: https://github.com/new
3. Lagyan ng pangalan: `scholar-ng-bayan` 
4. Piliin "Public" (para libre)
5. **HUWAG** i-check ang "Add a README file"
6. I-click ang **"Create repository"**

📝 **Tandaan:** Makikita mo ang mga command sa page na ito. Pero susundin natin ang commands sa ibaba.

---

### Hakbang 2: Buksan ang PowerShell/Terminal

1. Pumunta sa folder ng project mo: `c:\Users\Admin\Desktop\scholar_system_v3.4.1`
2. I-right click sa folder at piliin "Open in Terminal" o "Open PowerShell here"
3. O type sa address bar: `powershell` tapos Enter

---

### Hakbang 3: I-push ang Files sa GitHub

I-copy-paste mo ito **isa-isa** sa PowerShell:

```bash
# Step 1: I-initialize ang Git
git init
```
**Ano ang nangyari?** Nag-setup ng Git sa folder mo.

```bash
# Step 2: I-add lahat ng files
git add .
```
**Ano ang nangyari?** Sinabi sa Git na isama lahat ng files.

```bash
# Step 3: I-commit (i-save) ang files
git commit -m "Initial commit - Scholar ng Bayan v3.5"
```
**Ano ang nangyari?** Nag-save ng snapshot ng files mo.

```bash
# Step 4: I-connect sa GitHub repository mo
# ⚠️ PALITAN MO ANG <username> NG GITHUB USERNAME MO!
git remote add origin https://github.com/<username>/scholar-ng-bayan.git
```
**Ano ang nangyari?** Nag-link sa GitHub repository mo.

```bash
# Step 5: I-set ang main branch
git branch -M main
```
**Ano ang nangyari?** Ginawang "main" ang branch name.

```bash
# Step 6: I-upload sa GitHub!
git push -u origin main
```
**Ano ang nangyari?** Ina-upload na lahat ng files sa GitHub!

---

### ⚠️ KUNG MAY ERROR SA PAG-PUSH:

Kapag sinabing "authentication failed" or "password not accepted":

1. **Gumawa ng Personal Access Token:**
   - Puntahan: https://github.com/settings/tokens
   - Click "Generate new token (classic)"
   - Description: "PythonAnywhere Deployment"
   - Expiration: 90 days (o kahit ano)
   - I-check ang **"repo"** (dapat i-check lahat ng nasa ilalim nito)
   - I-scroll down at click "Generate token"
   - **I-copy ang token!** (Hindi mo na ito makikita ulit!)

2. **I-use ang token sa pag-push:**
```bash
# Palitan ang <TOKEN> at <USERNAME>
git push https://<TOKEN>@github.com/<USERNAME>/scholar-ng-bayan.git main
```

3. **Success!** Puntahan ang `https://github.com/<username>/scholar-ng-bayan` - makikita mo na doon ang files mo!

---

## 📚 BAHAGI 2: I-DEPLOY SA PYTHONANYWHERE

### Hakbang 1: Mag-login sa PythonAnywhere

1. Puntahan: https://www.pythonanywhere.com/login/
2. Mag-login
3. Makikita mo ang Dashboard

---

### Hakbang 2: Buksan ang Bash Console

1. Sa Dashboard, hanapin ang **"New console:"**
2. I-click ang **"$ Bash"**
3. Mag-oopen ang terminal/console (itim na screen with commands)

---

### Hakbang 3: I-download ang Code mo mula GitHub

Sa Bash console, i-type ito (PALITAN ang `<username>`):

```bash
# Check kung saan ka ngayon (dapat /home/<your_pythonanywhere_username>)
pwd
```

```bash
# I-clone (i-download) ang repository mo
# ⚠️ PALITAN ANG <username> NG GITHUB USERNAME MO!
git clone https://github.com/<username>/scholar-ng-bayan.git scholar_system_v3.4.1
```

**Ano ang nangyari?** Dina-download niya lahat ng files mula sa GitHub!

```bash
# Pumasok sa folder
cd scholar_system_v3.4.1
```

```bash
# Tingnan kung nandoon ang files
ls -la
```

**Dapat makita mo:** ang app.py, models.py, templates, static, at iba pang files!

---

### Hakbang 4: Gumawa ng Virtual Environment

**Bakit kailangan?** Para hindi mag-conflict ang Python packages.

```bash
# Gumawa ng virtual environment
mkvirtualenv --python=/usr/bin/python3.10 scholarenv
```

**Ano ang nangyari?** Gumawa ng isolated Python environment.

```bash
# I-activate (dapat makita mo ang "(scholarenv)" sa left side)
workon scholarenv
```

```bash
# I-update ang pip
pip install --upgrade pip
```

---

### Hakbang 5: I-install ang Kailangang Packages

I-copy-paste mo ito **lahat** (one batch lang):

```bash
pip install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Flask-Login==0.6.3
pip install Flask-WTF==1.1.1 Werkzeug==2.3.7 WTForms==3.0.1
pip install Pillow==10.0.0 python-dotenv==1.0.0 qrcode==7.4.2
pip install Flask-SocketIO==5.3.6 email-validator==2.0.0
pip install reportlab==4.4.4 openpyxl==3.1.5
pip install python-dateutil==2.8.2 python-socketio==5.9.0
pip install Flask-Limiter==4.0.0 Flask-Caching==2.3.1
```

**Maghintay ng 2-5 minutes.** Mag-i-install siya ng lahat ng libraries.

**Ano ang nangyari?** Nag-install ng lahat ng kailangan ng system mo para tumakbo.

---

### Hakbang 6: Gumawa ng Upload Folders

```bash
# Siguraduhing nasa tamang folder ka
cd ~/scholar_system_v3.4.1
```

```bash
# Gumawa ng folders para sa uploads
mkdir -p static/uploads/profiles
mkdir -p static/uploads/documents
mkdir -p static/uploads/qr_codes
mkdir -p static/uploads/grades
```

```bash
# I-set ang permissions para ma-access
chmod -R 755 static/uploads
```

**Ano ang nangyari?** Ginawa ang folders kung saan mag-sa-save ng uploaded files.

---

### Hakbang 7: Gumawa ng .env File (Configuration)

```bash
# Gumawa ng .env file
nano .env
```

**Mag-oopen ang text editor.** I-type mo ito (o copy-paste):

```
SECRET_KEY=PALITAN_MO_TO_NG_RANDOM_STRING_12345ABC
DATABASE_URL=sqlite:///scholar_system.db
FLASK_ENV=production
DEBUG=False
```

**IMPORTANTE:** Palitan ang `SECRET_KEY` ng random characters! Example:
```
SECRET_KEY=9kL2mN5pQ8rT1vY4xZ7aC3fH6jK9mP2sW5zX8cV1bN4
```

**Pag tapos:**
1. Press `Ctrl + O` (letter O, hindi zero) - para mag-save
2. Press `Enter` - para confirm
3. Press `Ctrl + X` - para mag-exit

**Ano ang nangyari?** Nag-setup ng environment variables (settings) para sa app mo.

---

### Hakbang 8: Gumawa ng Database

```bash
# I-run ang Python
python3
```

**Mag-oopen ang Python prompt** (`>>>` yung nakikita mo).

I-type mo ito **isa-isa**:

```python
from app import app, db
```
Press Enter.

```python
with app.app_context():
    db.create_all()
    print("✅ Database created successfully!")
```
Press Enter **DALAWANG BESES** (para mag-execute).

```python
exit()
```

**Ano ang nangyari?** Nag-create ng database file (scholar_system.db) with all tables!

---

### Hakbang 9: I-setup ang Web App

#### A. Gumawa ng Web App

1. **Bumalik sa PythonAnywhere Dashboard**
   - Puntahan ang tab na may PythonAnywhere
   - I-click sa dashboard o mag-refresh

2. **I-click ang "Web" tab** sa top menu (nasa navigation bar)

3. **I-click ang "Add a new web app"** (blue button)

4. **Piliin ang domain name**
   - Default: `<username>.pythonanywhere.com`
   - I-click "Next"

5. **Piliin "Manual configuration"** 
   - **HUWAG** piliin ang "Flask" preset
   - Piliin "Manual configuration"
   - I-click "Next"

6. **Piliin "Python 3.10"**
   - I-click "Python 3.10"
   - I-click "Next"

**Tapos na! Makikita mo na ang Web app configuration page.**

---

#### B. I-configure ang WSGI File

**Ano ang WSGI?** Ito ang tulay between PythonAnywhere at Flask app mo.

1. **Scroll down** sa Web tab hanggang sa **"Code"** section

2. **I-click** ang WSGI configuration file link 
   - Usually: `/var/www/<username>_pythonanywhere_com_wsgi.py`
   - Mag-oopen ang editor

3. **I-delete LAHAT ng code** na nandoon (Ctrl+A, then Delete)

4. **I-paste ito** (PALITAN ang `<username>` ng PythonAnywhere username mo):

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

5. **I-save** - Press `Ctrl + S` o i-click ang "Save" button

**Ano ang nangyari?** Sinabi mo sa PythonAnywhere kung paano i-run ang app mo.

---

#### C. I-set ang Virtual Environment

1. **Scroll** sa Web tab hanggang makita mo ang **"Virtualenv"** section

2. **I-click** ang link na "Enter path to a virtualenv, if desired"

3. **I-type** (PALITAN ang `<username>`):
   ```
   /home/<username>/.virtualenvs/scholarenv
   ```

4. **I-click** ang ✓ (check mark) o press Enter

5. **Dapat makita mo** ang Python 3.10 at ang path mo

**Ano ang nangyari?** Sinabi mo sa PythonAnywhere na gamitin ang virtualenv na ginawa mo.

---

#### D. I-configure ang Static Files

**Ano ang static files?** Ang CSS, JavaScript, images, etc.

1. **Scroll** sa Web tab hanggang sa **"Static files"** section

2. **I-click** ang "Enter URL" link:
   - **URL:** Type `/static/`
   - **Directory:** Type `/home/<username>/scholar_system_v3.4.1/static` (PALITAN ang `<username>`)
   - **I-click** ang ✓ (check mark)

**Ano ang nangyari?** Sinabi mo kung nasaan ang CSS, JS, at images.

---

### Hakbang 10: I-launch ang Website! 🚀

1. **Scroll to top** ng Web tab

2. **I-click** ang **green "Reload" button**
   - Button text: "Reload <username>.pythonanywhere.com"

3. **Maghintay** ng 5-10 seconds

4. **I-click** ang link ng website mo:
   - `https://<username>.pythonanywhere.com`

5. **CONGRATULATIONS!** 🎉 Dapat lumabas na ang Scholar ng Bayan system mo!

---

## 🎊 PART 3: I-TEST ANG WEBSITE MO

### Mag-login:
- **Username:** `admin`
- **Password:** `admin123`

### I-test:
- ✅ Nag-load ba ang website?
- ✅ Nakapag-login ka ba?
- ✅ Nag-wowork ang dashboard?
- ✅ Makakapag-create ba ng user?
- ✅ Makakapag-upload ba ng document?

---

## 🔒 SECURITY: GAWIN MO AGAD!

### 1. Palitan ang Admin Password
1. Mag-login as admin
2. Punta sa Settings o Profile
3. Change password from `admin123` to something strong
4. Example: `MyStr0ng!Pass2024`

### 2. Palitan ang SECRET_KEY
1. Sa Bash console:
   ```bash
   cd ~/scholar_system_v3.4.1
   nano .env
   ```
2. Palitan ang SECRET_KEY to random string
3. Save (Ctrl+O, Enter, Ctrl+X)
4. Reload web app

---

## 🔄 PAG MAY BINAGO KA SA CODE

### Sa Computer Mo:
```bash
# 1. I-commit ang changes
git add .
git commit -m "Ito ang binago ko"
git push origin main
```

### Sa PythonAnywhere:
```bash
# 1. Buksan ang Bash console
cd ~/scholar_system_v3.4.1

# 2. I-pull ang updates
git pull origin main

# 3. Kung may bagong packages
workon scholarenv
pip install -r requirements.txt

# 4. Reload web app (sa Web tab)
```

---

## 🆘 KUNG MAY PROBLEMA

### Error 500 - "Something went wrong"

**Tingnan ang error log:**
1. Punta sa Web tab
2. I-click ang "Error log" link
3. Basahin ang error
4. I-Google ang error o tanungin ang AI

**Common causes:**
- Mali ang path sa WSGI file
- Hindi na-activate ang virtualenv
- May missing package

**Solution:**
```bash
workon scholarenv
cd ~/scholar_system_v3.4.1
pip install <missing-package>
# Then reload web app
```

---

### CSS/JavaScript Hindi Nag-load

**Ang site nag-load pero walang design?**

1. Punta sa Web tab
2. Check ang Static files configuration
3. URL dapat: `/static/`
4. Directory dapat: `/home/<username>/scholar_system_v3.4.1/static`
5. Reload web app

---

### Database Error

**May "database locked" or "cannot open database"?**

```bash
cd ~/scholar_system_v3.4.1

# Delete old database
rm scholar_system.db

# Create new database
python3
>>> from app import app, db
>>> with app.app_context():
...     db.create_all()
>>> exit()

# Reload web app
```

---

### Module Not Found Error

**May "ModuleNotFoundError: No module named..."?**

```bash
workon scholarenv
pip install <module-name>
# Then reload web app
```

---

### Camera/QR Scanner Hindi Gumagana

**EXPECTED:** Ang camera ay hindi gumagana sa HTTP (free tier).

**Kailangan ng HTTPS** (paid tier lang).

**Workaround:**
- Gamitin ang manual QR code entry
- O mag-upload ng QR code image
- Client-side QR scanning (sa browser) works pa rin

---

## 📱 CONGRATULATIONS! 🎉

**Nag-deploy ka na ng website mo!**

**Your live website:** `https://<username>.pythonanywhere.com`

### I-share mo na sa:
- Mga scholars
- Administrators  
- Teachers
- Staff

---

## 📞 NEED MORE HELP?

1. **Check ang detailed guide:** `PYTHONANYWHERE_DEPLOYMENT.md`
2. **Check ang checklist:** `GITHUB_DEPLOYMENT_CHECKLIST.md`
3. **PythonAnywhere Forums:** https://www.pythonanywhere.com/forums/
4. **PythonAnywhere Help:** https://help.pythonanywhere.com/

---

**Version:** 3.5  
**Updated:** November 2024  
**Language:** Tagalog/Filipino  
**Difficulty:** Beginner-Friendly ✅

**Salamat at good luck sa deployment! 🚀🇵🇭**
