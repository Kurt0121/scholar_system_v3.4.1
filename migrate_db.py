from app import app, db
import os

def migrate_database():
    # Get the database file path
    db_path = os.path.join(app.instance_path, 'db.sqlite3')
    
    # Delete the old database if it exists
    if os.path.exists(db_path):
        print(f"Removing old database at {db_path}")
        os.remove(db_path)
    
    # Create the instance folder if it doesn't exist
    if not os.path.exists(app.instance_path):
        print(f"Creating instance folder at {app.instance_path}")
        os.makedirs(app.instance_path)
    
    # Create all tables with the new schema
    with app.app_context():
        print("Creating new database with updated schema...")
        db.create_all()
        print("Database migration complete!")

if __name__ == '__main__':
    migrate_database()