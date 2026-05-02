import sqlite3
import os
from config import DATABASE_PATH, DATABASE_NAME

class AuthModel:
    def __init__(self):
        self.db_path = os.path.join(DATABASE_PATH, DATABASE_NAME)

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def create_auth_credentials(self, identity_id, password_hash, salt, auth_level):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO auth_credentials (identity_id, password_hash, salt, auth_level, first_login)
                VALUES (?, ?, ?, ?, 1)
            ''', (identity_id, password_hash, salt, auth_level))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            conn.rollback()
            return False
        finally:
            conn.close()

    def get_auth_credentials(self, identity_id_or_email):
        conn = self._get_connection()
        cursor = conn.cursor()
        # Allow lookup by ID or Email
        cursor.execute('''
            SELECT a.* FROM auth_credentials a
            JOIN identities i ON a.identity_id = i.id
            WHERE i.id = ? OR i.personal_email = ?
        ''', (identity_id_or_email, identity_id_or_email))
        result = cursor.fetchone()
        conn.close()
        if result:
            columns = [description[0] for description in cursor.description]
            return dict(zip(columns, result))
        return None

    def update_auth_credentials(self, identity_id, updates):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            set_clause = ', '.join([f'{k} = ?' for k in updates.keys()])
            values = list(updates.values())
            values.append(identity_id)
            cursor.execute(f'UPDATE auth_credentials SET {set_clause} WHERE identity_id = ?', values)
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            return False
        finally:
            conn.close()

    def set_mfa_enabled(self, identity_id, enabled):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            # Ensure column exists
            try:
                cursor.execute('ALTER TABLE auth_credentials ADD COLUMN mfa_enabled BOOLEAN DEFAULT 0')
            except sqlite3.OperationalError:
                pass # Column already exists
            
            cursor.execute('UPDATE auth_credentials SET mfa_enabled = ? WHERE identity_id = ?', (int(enabled), identity_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error setting MFA: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

    def log_audit_event(self, timestamp, identity_id, event_type, success, ip_address=None, mfa_used=None, failure_reason=None, session_id=None):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO auth_audit_log (timestamp, identity_id, event_type, success, ip_address, mfa_used, failure_reason, session_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (timestamp, identity_id, event_type, success, ip_address, mfa_used, failure_reason, session_id))
            conn.commit()
        except Exception as e:
            print(f"Error logging audit event: {e}")
            conn.rollback()
        finally:
            conn.close()

    def create_session(self, session_id, identity_id, created_at, expires_at, ip_address, auth_level):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO auth_sessions (session_id, identity_id, created_at, expires_at, ip_address, auth_level, is_active)
                VALUES (?, ?, ?, ?, ?, ?, 1)
            ''', (session_id, identity_id, created_at, expires_at, ip_address, auth_level))
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            return False
        finally:
            conn.close()

    def get_active_session(self, session_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM auth_sessions WHERE session_id = ? AND is_active = 1
        ''', (session_id,))
        result = cursor.fetchone()
        conn.close()
        if result:
            columns = [description[0] for description in cursor.description]
            return dict(zip(columns, result))
        return None

    def invalidate_session(self, session_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('UPDATE auth_sessions SET is_active = 0 WHERE session_id = ?', (session_id,))
            conn.commit()
        finally:
            conn.close()

    def invalidate_all_sessions(self, identity_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('UPDATE auth_sessions SET is_active = 0 WHERE identity_id = ?', (identity_id,))
            conn.commit()
        finally:
            conn.close()

    def add_password_history(self, identity_id, password_hash, created_at):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO password_history (identity_id, password_hash, created_at)
                VALUES (?, ?, ?)
            ''', (identity_id, password_hash, created_at))
            conn.commit()
            # Enforce keeping only last 5
            cursor.execute('''
                DELETE FROM password_history 
                WHERE id NOT IN (
                    SELECT id FROM password_history 
                    WHERE identity_id = ? 
                    ORDER BY created_at DESC LIMIT 5
                ) AND identity_id = ?
            ''', (identity_id, identity_id))
            conn.commit()
        except Exception as e:
            print(e)
            conn.rollback()
        finally:
            conn.close()

    def get_password_history(self, identity_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT password_hash FROM password_history WHERE identity_id = ? ORDER BY created_at DESC
        ''', (identity_id,))
        results = cursor.fetchall()
        conn.close()
        return [r[0] for r in results]

    def add_mfa_method(self, identity_id, method_type, secret):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO mfa_methods (identity_id, method_type, secret, is_active)
                VALUES (?, ?, ?, 1)
            ''', (identity_id, method_type, secret))
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            return False
        finally:
            conn.close()

    def get_mfa_methods(self, identity_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM mfa_methods WHERE identity_id = ? AND is_active = 1
        ''', (identity_id,))
        results = cursor.fetchall()
        conn.close()
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, row)) for row in results]

    def disable_mfa_method(self, method_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('UPDATE mfa_methods SET is_active = 0 WHERE id = ?', (method_id,))
            conn.commit()
        finally:
            conn.close()
