import bcrypt
import sqlite3
import os
from datetime import datetime, date

def bootstrap_admin():
    db_path = os.path.join("database", "university.db")
    
    if not os.path.exists("database"):
        os.makedirs("database")
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("Checking database for Admin account...")
    
    # Check if admin already exists
    cursor.execute("SELECT id FROM identities WHERE personal_email = 'admin@university.edu'")
    admin = cursor.fetchone()
    
    identity_id = "ADM202600001"
    
    if not admin:
        print("Creating new System Administrator identity...")
        cursor.execute('''
            INSERT INTO identities (id, type, first_name, last_name, date_of_birth, personal_email, status, creation_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (identity_id, "IT Admin", "System", "Administrator", "1980-01-01", "admin@university.edu", "Active", date.today().isoformat()))
        
        cursor.execute('''
            INSERT INTO staff (identity_id, assigned_department_service, job_title)
            VALUES (?, ?, ?)
        ''', (identity_id, "IT", "System Administrator"))
        conn.commit()
    else:
        identity_id = admin[0]
        print(f"Admin identity found: {identity_id}")

    print("Setting up Authentication Credentials for Admin...")
    password = "AdminPassword123!"
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    
    # Insert or Replace so we always set the password to what we expect
    cursor.execute('''
        INSERT OR REPLACE INTO auth_credentials (identity_id, password_hash, salt, auth_level, failed_attempts, first_login)
        VALUES (?, ?, ?, 'L4', 0, 1)
    ''', (identity_id, hashed.decode('utf-8'), salt.decode('utf-8')))
    
    conn.commit()
    conn.close()
    
    print("\n" + "="*35)
    print("--- ADMIN ACCOUNT CREATED ---")
    print(f"Email: admin@university.edu")
    print(f"Password: {password}")
    print("="*35 + "\n")
    print("You can now use these credentials to log in.")

if __name__ == "__main__":
    bootstrap_admin()
