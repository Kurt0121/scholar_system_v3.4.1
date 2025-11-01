# ✅ DEPLOYMENT CHECKLIST
## I-print mo ito at i-check habang nag-deploy!

---

## 📦 PART 1: GITHUB (5 minutes)

- [ ] **1.1** May GitHub account na
- [ ] **1.2** Create new repository
      - Name: `scholar-system`
      - Public
      - No README, no .gitignore
- [ ] **1.3** Upload files (EXCEPT: venv/, __pycache__, *.db)
- [ ] **1.4** Commit: "Initial commit"
- [ ] **1.5** ✅ Files naka-upload na sa GitHub

**GitHub Repo URL ko:** `https://github.com/_____________/scholar-system`

---

## 🌐 PART 2: PYTHONANYWHERE SETUP (10 minutes)

### Account Setup
- [ ] **2.1** Create PythonAnywhere account (FREE)
- [ ] **2.2** Verify email
- [ ] **2.3** Login successful

**My PythonAnywhere Username:** `_____________________`

**My Website URL:** `https://_________________.pythonanywhere.com`

---

### Bash Console Commands

- [ ] **2.4** Open Bash console
- [ ] **2.5** Clone repository:
      ```bash
      git clone https://github.com/USERNAME/scholar-system.git
      cd scholar-system
      ```

- [ ] **2.6** Create virtual environment:
      ```bash
      python3.10 -m venv venv
      source venv/bin/activate
      ```

- [ ] **2.7** Install packages:
      ```bash
      pip install --upgrade pip
      pip install -r requirements_production.txt
      ```
      ⏱️ Wait 2-3 minutes

- [ ] **2.8** Create folders:
      ```bash
      mkdir -p static/uploads/profiles
      mkdir -p static/uploads/documents
      mkdir -p static/uploads/attachments
      chmod 755 static/uploads -R
      ```

- [ ] **2.9** Initialize database:
      ```bash
      python init_db.py
      ```

- [ ] **2.10** Create admin account:
      ```python
      python
      # Copy-paste from Step 2.8 in guide
      # Then: exit()
      ```

**Admin Login:** `admin` / `Admin123!`

---

### Web Configuration

- [ ] **2.11** Web tab → Add new web app
      - Manual configuration
      - Python 3.10

- [ ] **2.12** Configure WSGI file
      - Click WSGI configuration file link
      - DELETE all
      - Paste new code (change username 2x!)
      - SAVE

**My project path:** `/home/______________/scholar-system`

- [ ] **2.13** Set Virtualenv path
      - Enter: `/home/USERNAME/scholar-system/venv`
      - See checkmark ✅

- [ ] **2.14** Configure Static Files
      - URL: `/static`
      - Directory: `/home/USERNAME/scholar-system/static`

- [ ] **2.15** Environment Variables (optional)
      - SECRET_KEY: (generate random)
      - FLASK_ENV: production

---

## 🚀 LAUNCH!

- [ ] **2.16** Click big green **RELOAD** button
- [ ] **2.17** Wait 10 seconds
- [ ] **2.18** Click your website URL
- [ ] **2.19** ✅ Website loads!

---

## 🧪 TESTING

- [ ] Homepage shows
- [ ] Login page works
- [ ] Login as admin (admin / Admin123!)
- [ ] Dashboard loads
- [ ] Can create announcement
- [ ] Can access Support
- [ ] Messages work
- [ ] Profile loads

---

## ✅ SUCCESS!

**Website is LIVE:** `https://_________________.pythonanywhere.com`

**Share with users!** 🎉

---

## 📝 NOTES

Lagyan ng notes kung may problema:

**Problem 1:**
____________________________________________

**Solution:**
____________________________________________

**Problem 2:**
____________________________________________

**Solution:**
____________________________________________

---

## 🔄 QUICK REFERENCE

### Update code:
```bash
cd ~/scholar-system
git pull
# Then: Web tab → Reload
```

### View errors:
```
Web tab → Error log
```

### Restart:
```
Web tab → Reload button
```

### Backup database:
```bash
cd ~/scholar-system
cp scholar_ng_bayan.db backup.db
```

---

**Date deployed:** _______________
**Time deployed:** _______________
**Deployed by:** _______________

✅ **DEPLOYMENT COMPLETE!**
