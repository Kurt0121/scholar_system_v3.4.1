from app import app
from models import db, User, Batch
from datetime import datetime
import os

def init_db():
    db_path = os.path.join('instance', 'database.db')
    
    # Make sure instance folder exists
    if not os.path.exists('instance'):
        os.makedirs('instance')
    
    # Remove existing database
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print(f"✓ Removed existing database: {db_path}")
        except Exception as e:
            print(f"✗ Error removing database: {e}")
            return
            
    with app.app_context():
        print("Dropping all tables...")
        db.drop_all()
        print("✓ Dropped all tables")
        
        print("Creating tables...")
        db.create_all()
        print("✓ Created all tables")
        
        print("Creating admin user...")
        # Create default admin user
        admin = User(
            username='admin',
            email='admin@scholarngbayan.com',
            first_name='System',
            middle_name='',
            last_name='Administrator',
            birthdate=datetime(1990, 1, 1).date(),
            gender='Male',
            civil_status='Single',
            contact_number='+639000000000',
            barangay='Poblacion',
            municipality='General Tinio',
            province='Nueva Ecija',
            role='super_admin',
            profile_pic='default_profile.png',
            is_active=True
        )
        admin.set_password('admin123')
        
        # Create 12 permanent batches
        for i in range(1, 13):
            batch_name = f"Batch {i}"
            # Check if batch already exists
            if not Batch.query.filter_by(name=batch_name).first():
                batch = Batch(
                    name=batch_name,
                    description=f"Scholarship batch {i}",
                    is_active=True
                )
                db.session.add(batch)
        
        db.session.add(admin)
        db.session.add(batch)
        
        try:
            db.session.commit()
            print("✓ Successfully created admin user and default batch")
            print("\nYou can now login with:")
            print("Username: admin")
            print("Password: admin123")
        except Exception as e:
            db.session.rollback()
            print(f"✗ Error creating admin user: {e}")
            print("Error details:", str(e))
            print("Rolling back changes...")

if __name__ == '__main__':
    init_db()