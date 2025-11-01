from app import app, db
from models import Document, User
from sqlalchemy import text
from datetime import datetime

with app.app_context():
    try:
        # Add approval_status column
        db.session.execute(text('ALTER TABLE documents ADD COLUMN approval_status VARCHAR(50) DEFAULT "pending"'))
        print("Added 'approval_status' column to 'documents' table.")

        # Add approved_by column
        db.session.execute(text('ALTER TABLE documents ADD COLUMN approved_by INTEGER'))
        print("Added 'approved_by' column to 'documents' table.")

        # Add approved_at column
        db.session.execute(text('ALTER TABLE documents ADD COLUMN approved_at DATETIME'))
        print("Added 'approved_at' column to 'documents' table.")

        # Add foreign key constraint for approved_by
        db.session.execute(text('CREATE INDEX ix_documents_approved_by ON documents (approved_by)'))
        db.session.execute(text('CREATE TRIGGER fk_documents_approved_by_users '
                                'BEFORE INSERT ON documents '
                                'FOR EACH ROW BEGIN '
                                'SELECT RAISE(ABORT, "Foreign key violation: approved_by not found in users") '
                                'WHERE NEW.approved_by IS NOT NULL AND (SELECT id FROM users WHERE id = NEW.approved_by) IS NULL; '
                                'END;'))
        print("Added foreign key constraint for 'approved_by' to 'users' table.")

        db.session.commit()
        print("Database migration complete: Added approval fields to Document model.")

    except Exception as e:
        db.session.rollback()
        print(f"Error during migration: {e}")
