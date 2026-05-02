# models/identity_model.py
import sqlite3
import os
from config import DATABASE_PATH, DATABASE_NAME

class IdentityModel:
    def __init__(self):
        self.db_path = os.path.join(DATABASE_PATH, DATABASE_NAME)
        self._ensure_db_directory()
        self._create_tables()

    def _ensure_db_directory(self):
        os.makedirs(DATABASE_PATH, exist_ok=True)

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _create_tables(self):
        conn = self._get_connection()
        cursor = conn.cursor()

        # Common Identity Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS identities (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                date_of_birth TEXT NOT NULL,
                place_of_birth TEXT,
                nationality TEXT,
                gender TEXT,
                personal_email TEXT UNIQUE NOT NULL,
                phone_number TEXT,
                status TEXT NOT NULL DEFAULT 'Pending',
                creation_date TEXT NOT NULL
            )
        ''')

        # Student Specific Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                identity_id TEXT PRIMARY KEY,
                national_id_number TEXT,
                high_school_diploma TEXT,
                chosen_major_program TEXT,
                entry_year INTEGER,
                academic_status TEXT, -- active, suspended, graduated, expelled
                faculty_and_department TEXT,
                student_group TEXT,
                scholarship_status TEXT, -- yes/no
                FOREIGN KEY (identity_id) REFERENCES identities(id)
            )
        ''')

        # Faculty Specific Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS faculty (
                identity_id TEXT PRIMARY KEY,
                rank TEXT,
                employment_category TEXT,
                appointment_start_date TEXT,
                primary_department TEXT,
                secondary_departments TEXT,
                office TEXT,
                phd_institution TEXT,
                research_areas TEXT,
                habilitation_to_supervise_research TEXT, -- yes/no
                contract_type TEXT,
                contract_start_date TEXT,
                contract_end_date TEXT,
                teaching_hours INTEGER,
                FOREIGN KEY (identity_id) REFERENCES identities(id)
            )
        ''')

        # Staff Specific Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS staff (
                identity_id TEXT PRIMARY KEY,
                assigned_department_service TEXT,
                job_title TEXT,
                grade TEXT,
                date_of_entry_to_university TEXT,
                FOREIGN KEY (identity_id) REFERENCES identities(id)
            )
        ''')

        # --- Modification History Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS modification_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                identity_id TEXT NOT NULL,
                modification_date TEXT NOT NULL,
                modified_fields TEXT NOT NULL,
                FOREIGN KEY (identity_id) REFERENCES identities(id)
            )
        ''')

        # --- Auth Credentials Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS auth_credentials (
                identity_id TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                auth_level TEXT NOT NULL,
                failed_attempts INTEGER DEFAULT 0,
                lock_until TEXT,
                first_login BOOLEAN DEFAULT 1,
                last_password_change TEXT,
                FOREIGN KEY (identity_id) REFERENCES identities(id)
            )
        ''')

        # --- Password History Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS password_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                identity_id TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (identity_id) REFERENCES identities(id)
            )
        ''')

        # --- MFA Methods Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mfa_methods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                identity_id TEXT NOT NULL,
                method_type TEXT NOT NULL,
                secret TEXT NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (identity_id) REFERENCES identities(id)
            )
        ''')

        # --- Auth Sessions Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS auth_sessions (
                session_id TEXT PRIMARY KEY,
                identity_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                ip_address TEXT,
                is_active BOOLEAN DEFAULT 1,
                auth_level TEXT NOT NULL,
                FOREIGN KEY (identity_id) REFERENCES identities(id)
            )
        ''')

        # --- Auth Audit Log Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS auth_audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                identity_id TEXT,
                event_type TEXT NOT NULL,
                success BOOLEAN NOT NULL,
                ip_address TEXT,
                mfa_used BOOLEAN,
                failure_reason TEXT,
                session_id TEXT
            )
        ''')

        conn.commit()
        conn.close()

    def create_identity(self, identity_data, specific_data=None):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO identities (id, type, first_name, last_name, date_of_birth, place_of_birth,
                                        nationality, gender, personal_email, phone_number, status, creation_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                identity_data['id'], identity_data['type'], identity_data['first_name'],
                identity_data['last_name'], identity_data['date_of_birth'], identity_data.get('place_of_birth'),
                identity_data.get('nationality'), identity_data.get('gender'), identity_data['personal_email'],
                identity_data.get('phone_number'), identity_data['status'], identity_data['creation_date']
            ))

            if specific_data:
                identity_type = identity_data['type']
                if identity_type in ["Student", "PhD Student"]:
                    cursor.execute('''
                        INSERT INTO students (identity_id, national_id_number, high_school_diploma,
                                            chosen_major_program, entry_year, academic_status,
                                            faculty_and_department, student_group, scholarship_status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        identity_data['id'], specific_data.get('national_id_number'),
                        specific_data.get('high_school_diploma'), specific_data.get('chosen_major_program'),
                        specific_data.get('entry_year'), specific_data.get('academic_status'),
                        specific_data.get('faculty_and_department'), specific_data.get('student_group'),
                        specific_data.get('scholarship_status')
                    ))
                elif identity_type == "Faculty":
                    cursor.execute('''
                        INSERT INTO faculty (identity_id, rank, employment_category, appointment_start_date,
                                            primary_department, secondary_departments, office, phd_institution,
                                            research_areas, habilitation_to_supervise_research, contract_type,
                                            contract_start_date, contract_end_date, teaching_hours)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        identity_data['id'], specific_data.get('rank'), specific_data.get('employment_category'),
                        specific_data.get('appointment_start_date'), specific_data.get('primary_department'),
                        specific_data.get('secondary_departments'), specific_data.get('office'),
                        specific_data.get('phd_institution'), specific_data.get('research_areas'),
                        specific_data.get('habilitation_to_supervise_research'), specific_data.get('contract_type'),
                        specific_data.get('contract_start_date'), specific_data.get('contract_end_date'),
                        specific_data.get('teaching_hours')
                    ))
                elif identity_type in ["Staff", "Temporary", "IT Admin"]:
                    cursor.execute('''
                        INSERT INTO staff (identity_id, assigned_department_service, job_title, grade,
                                        date_of_entry_to_university)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (
                        identity_data['id'], specific_data.get('assigned_department_service'),
                        specific_data.get('job_title'), specific_data.get('grade'),
                        specific_data.get('date_of_entry_to_university')
                    ))

            conn.commit()
            return True
        except sqlite3.IntegrityError as e:
            print(f"Database Integrity Error: {e}")
            conn.rollback()
            return False
        except Exception as e:
            print(f"Error creating identity: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

    def get_identity(self, identity_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM identities WHERE id = ?', (identity_id,))
        identity = cursor.fetchone()
        conn.close()
        if identity:
            # Convert tuple to dict for easier access
            columns = [description[0] for description in cursor.description]
            return dict(zip(columns, identity))
        return None

    def get_specific_data(self, identity_id, identity_type):
        conn = self._get_connection()
        cursor = conn.cursor()
        specific_data = None
        if identity_type in ["Student", "PhD Student"]:
            cursor.execute('SELECT * FROM students WHERE identity_id = ?', (identity_id,))
        elif identity_type == "Faculty":
            cursor.execute('SELECT * FROM faculty WHERE identity_id = ?', (identity_id,))
        elif identity_type in ["Staff", "Temporary", "IT Admin"]:
            cursor.execute('SELECT * FROM staff WHERE identity_id = ?', (identity_id,))

        result = cursor.fetchone()
        if result:
            columns = [description[0] for description in cursor.description]
            specific_data = dict(zip(columns, result))
        conn.close()
        return specific_data


    # --- Advanced Search Filters
    def search_identities(self, query, filters=None):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        sql_query = '''
            SELECT * FROM identities
            WHERE (id LIKE ? OR first_name LIKE ? OR last_name LIKE ? OR personal_email LIKE ?)
        '''
        params = [f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%']
        
        if filters:
            if filters.get('status'):
                sql_query += ' AND status = ?'
                params.append(filters['status'])
            if filters.get('type'):
                sql_query += ' AND type = ?'
                params.append(filters['type'])
            if filters.get('year'):
                sql_query += ' AND id LIKE ?'
                # Check 4th to 7th character for year in format [TYPE][YEAR][NUMBER] (e.g., STU2024...)
                params.append(f'___{filters["year"]}%') # 3 underscores for 3-letter prefix

        cursor.execute(sql_query, tuple(params))
        results = cursor.fetchall()
        conn.close()
        # Convert list of tuples to list of dicts
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, row)) for row in results]

    def update_identity(self, identity_id, update_data, specific_update_data=None):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            # Update common identity fields
            if update_data:
                set_clause = ', '.join([f'{k} = ?' for k in update_data.keys()])
                values = list(update_data.values())
                values.append(identity_id)
                cursor.execute(f'UPDATE identities SET {set_clause} WHERE id = ?', values)

            # Update specific tables if data is provided
            if specific_update_data:
                identity_type = update_data.get('type') # Or fetch from DB if not in update_data
                if not identity_type:
                    identity = self.get_identity(identity_id)
                    identity_type = identity['type'] if identity else None

                if identity_type in ["Student", "PhD Student"]:
                    set_clause_specific = ', '.join([f'{k} = ?' for k in specific_update_data.keys()])
                    values_specific = list(specific_update_data.values())
                    values_specific.append(identity_id)
                    cursor.execute(f'UPDATE students SET {set_clause_specific} WHERE identity_id = ?', values_specific)
                elif identity_type == "Faculty":
                    set_clause_specific = ', '.join([f'{k} = ?' for k in specific_update_data.keys()])
                    values_specific = list(specific_update_data.values())
                    values_specific.append(identity_id)
                    cursor.execute(f'UPDATE faculty SET {set_clause_specific} WHERE identity_id = ?', values_specific)
                elif identity_type in ["Staff", "Temporary", "IT Admin"]:
                    set_clause_specific = ', '.join([f'{k} = ?' for k in specific_update_data.keys()])
                    values_specific = list(specific_update_data.values())
                    values_specific.append(identity_id)
                    cursor.execute(f'UPDATE staff SET {set_clause_specific} WHERE identity_id = ?', values_specific)

            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating identity {identity_id}: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

    def update_identity_status(self, identity_id, new_status):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('UPDATE identities SET status = ? WHERE id = ?', (new_status, identity_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating status for {identity_id}: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

    def deactivate_identity(self, identity_id):
        return self.update_identity_status(identity_id, 'Inactive')

    def get_last_id_number(self, id_prefix, current_year):
        conn = self._get_connection()
        cursor = conn.cursor()
        # Find the max number for the given prefix and year
        # This assumes the ID format [TYPE][YEAR][NUMBER] and NUMBER is numeric
        # Example: STU202400001 -> '00001'
        query = f"SELECT MAX(SUBSTR(id, {len(id_prefix) + 5}, LENGTH(id))) FROM identities WHERE id LIKE '{id_prefix}{current_year}%'"
        cursor.execute(query)
        last_number_str = cursor.fetchone()[0]
        conn.close()
        if last_number_str:
            return int(last_number_str)
        return 0 # No existing IDs for this prefix and year

    def get_all_identities(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM identities')
        results = cursor.fetchall()
        conn.close()
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, row)) for row in results]

    def get_emails(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT personal_email FROM identities')
        emails = [row[0] for row in cursor.fetchall()]
        conn.close()
        return set(emails)

    # --- Duplicate Check (Name + Date of Birth)
    def check_duplicate_name_dob(self, first_name, last_name, dob):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id FROM identities
            WHERE LOWER(first_name) = LOWER(?) AND LOWER(last_name) = LOWER(?) AND date_of_birth = ?
        ''', (first_name, last_name, dob))
        result = cursor.fetchone()
        conn.close()
        return result is not None

    # --- Modification History Logging
    def log_modification(self, identity_id, modified_fields):
        import json
        from datetime import datetime
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO modification_history (identity_id, modification_date, modified_fields)
                VALUES (?, ?, ?)
            ''', (identity_id, datetime.now().isoformat(), json.dumps(modified_fields)))
            conn.commit()
        except Exception as e:
            print(f"Error logging modification for {identity_id}: {e}")
            conn.rollback()
        finally:
            conn.close()