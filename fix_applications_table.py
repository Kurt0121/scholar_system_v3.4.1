import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'scholar_ng_bayan.db')

def ensure_applications_columns():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at: {DB_PATH}")
        return False

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("PRAGMA table_info(applications)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]

        # Add school_address if missing
        if 'school_address' not in column_names:
            print("Adding applications.school_address column...")
            cursor.execute("ALTER TABLE applications ADD COLUMN school_address TEXT DEFAULT '' NOT NULL")
            print("Added school_address")
        else:
            print("applications.school_address already exists")

        # Add school_type if missing
        if 'school_type' not in column_names:
            print("Adding applications.school_type column...")
            cursor.execute("ALTER TABLE applications ADD COLUMN school_type VARCHAR(20) DEFAULT '' NOT NULL")
            print("Added school_type")
        else:
            print("applications.school_type already exists")

        conn.commit()
        print("\napplications table check complete.")
        return True
    except Exception as e:
        print(f"Error updating applications table: {e}")
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    ensure_applications_columns()


