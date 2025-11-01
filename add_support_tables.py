from app import app, db
from models import SupportTicket, SupportMessage

def add_support_tables():
    """
    Add support system tables to the existing database without deleting data.
    """
    with app.app_context():
        try:
            print("Adding support system tables...")
            
            # Create only the support tables
            db.create_all()
            
            print("✓ Support system tables created successfully!")
            print("  - SupportTicket table")
            print("  - SupportMessage table")
            print("\nSupport system is ready to use!")
            
        except Exception as e:
            print(f"✗ Error creating support tables: {e}")
            print("\nThis might mean the tables already exist, which is fine.")

if __name__ == '__main__':
    add_support_tables()
