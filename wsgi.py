import sys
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
