from app import app, db
from models import User, Batch
from datetime import datetime

with app.app_context():
    print("Dropping all tables...")
    db.drop_all()
    
    print("Creating all tables...")
    db.create_all()
    
    print("Creating default admin user...")
    admin = User(
        username='admin',
        email='admin@scholarngbayan.com',
        first_name='System',
        middle_name='',
        last_name='Administrator',
        name_extension='',
        birthdate=datetime(1990, 1, 1).date(),
        gender='Male',
        civil_status='Single',
        contact_number='+639000000000',
        house_number='123',
        street='Main Street',
        barangay='Poblacion',
        municipality='General Tinio',
        province='Nueva Ecija',
        role='super_admin',
        profile_pic='default_profile.png'
    )
    admin.set_password('admin123')
    db.session.add(admin)
    
    print("Creating 12 permanent batches...")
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
    
    db.session.commit()
    print("="*50)
    print("Database recreated successfully!")
    print("="*50)
    print("Default admin user created:")
    print("Username: admin")
    print("Password: admin123")
    print("="*50)