# fix_messages_table.py
import sqlite3
import os

def fix_messages_table():
    db_path = 'instance/scholar.db'
    
    if not os.path.exists(db_path):
        print("Database not found at:", db_path)
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check current columns in messages table
        cursor.execute("PRAGMA table_info(messages)")
        columns = cursor.fetchall()
        print("Current columns in messages table:")
        for col in columns:
            print(f"  {col[1]} ({col[2]})")
        
        # Check if is_archived column exists
        column_names = [col[1] for col in columns]
        if 'is_archived' not in column_names:
            print("\nAdding is_archived column...")
            cursor.execute("ALTER TABLE messages ADD COLUMN is_archived BOOLEAN DEFAULT 0")
            print("✓ Successfully added is_archived column")
        else:
            print("\n✓ is_archived column already exists")
        
        conn.commit()
        print("\n✓ Database fix completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    fix_messages_table()

