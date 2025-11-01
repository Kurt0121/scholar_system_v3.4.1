"""
Pre-deployment preparation script
Run this before deploying to check if everything is ready
"""
import os
import sys

def check_files():
    """Check if all required files exist"""
    print("📁 Checking required files...")
    
    required_files = [
        'app.py',
        'config.py',
        'models.py',
        'requirements.txt',
        'requirements_production.txt',
        'init_db.py',
        'add_support_tables.py',
        'support_bot.py',
        'forms.py'
    ]
    
    missing = []
    for file in required_files:
        if os.path.exists(file):
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} - MISSING!")
            missing.append(file)
    
    if missing:
        print(f"\n⚠️  Missing files: {', '.join(missing)}")
        return False
    else:
        print("\n✅ All required files present!")
        return True

def check_folders():
    """Check if required folders exist"""
    print("\n📂 Checking required folders...")
    
    required_folders = [
        'static',
        'static/uploads',
        'static/uploads/profiles',
        'static/uploads/documents',
        'static/uploads/attachments',
        'templates',
        'instance'
    ]
    
    for folder in required_folders:
        if os.path.exists(folder):
            print(f"  ✅ {folder}")
        else:
            print(f"  ⚠️  {folder} - Creating...")
            os.makedirs(folder, exist_ok=True)
    
    print("\n✅ All folders ready!")
    return True

def check_database():
    """Check if database exists"""
    print("\n🗄️  Checking database...")
    
    db_files = [
        'scholar_ng_bayan.db',
        'instance/db.sqlite3'
    ]
    
    found = False
    for db in db_files:
        if os.path.exists(db):
            print(f"  ✅ Database found: {db}")
            size = os.path.getsize(db) / 1024  # KB
            print(f"     Size: {size:.2f} KB")
            found = True
    
    if not found:
        print("  ⚠️  No database found. Run 'python init_db.py' to create one.")
        return False
    
    return True

def check_config():
    """Check configuration"""
    print("\n⚙️  Checking configuration...")
    
    try:
        from config import Config
        
        # Check secret key
        if Config.SECRET_KEY == 'scholar-ng-bayan-secret-key-2024':
            print("  ⚠️  WARNING: Using default SECRET_KEY")
            print("     Consider changing it for production!")
        else:
            print("  ✅ Custom SECRET_KEY set")
        
        # Check session lifetime
        print(f"  ✅ Session lifetime: {Config.PERMANENT_SESSION_LIFETIME}")
        print(f"  ✅ Remember cookie: {Config.REMEMBER_COOKIE_DURATION}")
        
        return True
    except Exception as e:
        print(f"  ❌ Error loading config: {e}")
        return False

def check_templates():
    """Check if important templates exist"""
    print("\n📄 Checking templates...")
    
    important_templates = [
        'base.html',
        'index.html',
        'login.html',
        'register.html',
        'dashboard.html',
        'support.html',
        'support_ticket.html',
        'support_admin.html'
    ]
    
    missing = []
    for template in important_templates:
        path = os.path.join('templates', template)
        if os.path.exists(path):
            print(f"  ✅ {template}")
        else:
            print(f"  ❌ {template} - MISSING!")
            missing.append(template)
    
    if missing:
        print(f"\n⚠️  Missing templates: {', '.join(missing)}")
        return False
    else:
        print("\n✅ All important templates present!")
        return True

def create_wsgi_template():
    """Create a WSGI template file"""
    print("\n📝 Creating WSGI template...")
    
    wsgi_content = """import sys
import os

# IMPORTANT: Replace 'YOURUSERNAME' with your PythonAnywhere username!
project_home = '/home/YOURUSERNAME/scholar_system_v3.4.1'
if project_home not in sys.path:
    sys.path = [project_home] + sys.path

# Set environment variables (optional)
os.environ['DATABASE_URL'] = 'sqlite:////home/YOURUSERNAME/scholar_system_v3.4.1/scholar_ng_bayan.db'

# Import Flask app
from app import app as application

# For debugging (remove in production)
if __name__ == '__main__':
    application.run()
"""
    
    with open('wsgi.py', 'w') as f:
        f.write(wsgi_content)
    
    print("  ✅ wsgi.py template created!")
    print("     Remember to edit it with your PythonAnywhere username!")

def main():
    """Run all checks"""
    print("="*60)
    print("🚀 DEPLOYMENT PREPARATION CHECK")
    print("="*60)
    
    results = []
    
    results.append(("Files", check_files()))
    results.append(("Folders", check_folders()))
    results.append(("Database", check_database()))
    results.append(("Config", check_config()))
    results.append(("Templates", check_templates()))
    
    create_wsgi_template()
    
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {name:15} {status}")
    
    all_passed = all(result for _, result in results)
    
    print("\n" + "="*60)
    if all_passed:
        print("🎉 ALL CHECKS PASSED!")
        print("\nYou're ready to deploy to PythonAnywhere!")
        print("\nNext steps:")
        print("  1. Create PythonAnywhere account")
        print("  2. Upload files or use Git")
        print("  3. Follow DEPLOYMENT_GUIDE.md")
    else:
        print("⚠️  SOME CHECKS FAILED")
        print("\nPlease fix the issues above before deploying.")
    print("="*60)

if __name__ == '__main__':
    main()
