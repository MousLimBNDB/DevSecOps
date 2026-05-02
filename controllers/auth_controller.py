# --- NEW DEMAND --- controllers/auth_controller.py
import bcrypt
import re
import pyotp
import uuid
from datetime import datetime, timedelta
from models.auth_model import AuthModel
from models.identity_model import IdentityModel

class AuthController:
    def __init__(self):
        self.model = AuthModel()
        self.identity_model = IdentityModel()

    def get_default_auth_level(self, identity_type, specific_data=None):
        if identity_type in ["Student", "PhD Student"]:
            # Int students get L2, normal L1
            # Mocking logic for int students (e.g. nationality not local)
            if specific_data and specific_data.get('nationality') and specific_data.get('nationality').lower() != "local":
                return "L2"
            return "L1"
        elif identity_type == "Faculty":
            # Department heads get L3
            if specific_data and specific_data.get('job_title', '').lower() == "department head":
                return "L3"
            return "L2"
        elif identity_type == "Staff":
            if specific_data and "hr" in specific_data.get('assigned_department_service', '').lower() or "payroll" in specific_data.get('assigned_department_service', '').lower():
                return "L3"
            return "L2"
        elif identity_type == "IT Admin": # Assuming a type mapping or role
            return "L4"
        elif identity_type == "Researchers":
            return "L2" # L3 if grant-funded
        elif identity_type == "Contractors" or identity_type == "Temporary":
            return "L1"
        return "L1"

    def hash_password(self, password):
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8'), salt.decode('utf-8')

    def check_password(self, password, hashed):
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

    def validate_password_strength(self, password, user_info=None):
        errors = []
        if len(password) < 8 or len(password) > 64:
            errors.append("Password must be between 8 and 64 characters.")
        
        complexity = 0
        if re.search(r"[A-Z]", password): complexity += 1
        if re.search(r"[a-z]", password): complexity += 1
        if re.search(r"[0-9]", password): complexity += 1
        if re.search(r"[!@#$%^&*]", password): complexity += 1
        
        if complexity < 3:
            errors.append("Password must contain 3 of 4: Uppercase, Lowercase, Number, Special Character (!@#$%^&*).")
            
        if user_info:
            first_name = user_info.get('first_name', '').lower()
            last_name = user_info.get('last_name', '').lower()
            dob = user_info.get('date_of_birth', '').replace('-', '')
            pwd_lower = password.lower()
            if first_name and len(first_name) > 2 and first_name in pwd_lower:
                errors.append("Password cannot contain your first name.")
            if last_name and len(last_name) > 2 and last_name in pwd_lower:
                errors.append("Password cannot contain your last name.")
            if dob and dob in pwd_lower:
                errors.append("Password cannot contain your date of birth.")
                
        return errors

    def setup_user_credentials(self, identity_id, identity_type, specific_data=None):
        auth_level = self.get_default_auth_level(identity_type, specific_data)
        # Temporary password for first login
        temp_pwd = f"Temp{uuid.uuid4().hex[:8]}!"
        hashed, salt = self.hash_password(temp_pwd)
        
        success = self.model.create_auth_credentials(identity_id, hashed, salt, auth_level)
        if success:
            return temp_pwd
        return None

    def login(self, identifier, password, ip_address):
        # 1. Fetch credentials
        creds = self.model.get_auth_credentials(identifier)
        if not creds:
            self.model.log_audit_event(datetime.utcnow().isoformat(), identifier, "Login", False, ip_address, False, "User not found")
            return False, "Invalid username or password.", None

        identity_id = creds['identity_id']
        
        # 2. Check Lockout
        if creds['lock_until']:
            lock_until = datetime.fromisoformat(creds['lock_until'])
            if datetime.utcnow() < lock_until:
                self.model.log_audit_event(datetime.utcnow().isoformat(), identity_id, "Login", False, ip_address, False, "Account locked")
                return False, "Account is temporarily locked. Try again later.", None
            else:
                # Lock expired, reset
                self.model.update_auth_credentials(identity_id, {'failed_attempts': 0, 'lock_until': None})

        # 3. Check Password
        if not self.check_password(password, creds['password_hash']):
            attempts = creds['failed_attempts'] + 1
            updates = {'failed_attempts': attempts}
            if attempts >= 5:
                updates['lock_until'] = (datetime.utcnow() + timedelta(minutes=30)).isoformat()
                
            self.model.update_auth_credentials(identity_id, updates)
            self.model.log_audit_event(datetime.utcnow().isoformat(), identity_id, "Login", False, ip_address, False, "Invalid password")
            return False, "Invalid username or password.", None

        # Success password
        self.model.update_auth_credentials(identity_id, {'failed_attempts': 0, 'lock_until': None})
        
        # 4. Check First Login
        if creds['first_login']:
            return True, "FIRST_LOGIN", {'identity_id': identity_id}

        # 5. Check MFA
        auth_level = creds['auth_level']
        mfa_enabled = creds.get('mfa_enabled', 0)
        
        if auth_level in ['L2', 'L3', 'L4']:
            # MFA is mandatory for high-security accounts
            return True, "MFA_REQUIRED", {'identity_id': identity_id, 'auth_level': auth_level}
        elif auth_level == 'L1' and mfa_enabled:
            # MFA is optional for L1, required only if enabled
            return True, "MFA_REQUIRED", {'identity_id': identity_id, 'auth_level': auth_level}

        # 6. Create Session (L1 Success)
        session_id = str(uuid.uuid4())
        expires = (datetime.utcnow() + timedelta(hours=12)).isoformat()
        self.model.create_session(session_id, identity_id, datetime.utcnow().isoformat(), expires, ip_address, auth_level)
        self.model.log_audit_event(datetime.utcnow().isoformat(), identity_id, "Login", True, ip_address, False, None, session_id)
        
        return True, "SUCCESS", {'session_id': session_id, 'identity_id': identity_id}

    def change_password(self, identity_id, new_password, user_info=None):
        errors = self.validate_password_strength(new_password, user_info)
        if errors:
            return False, errors
            
        history = self.model.get_password_history(identity_id)
        for old_hash in history:
            if self.check_password(new_password, old_hash):
                return False, ["Password cannot be one of your last 5 passwords."]
                
        hashed, salt = self.hash_password(new_password)
        self.model.update_auth_credentials(identity_id, {
            'password_hash': hashed,
            'salt': salt,
            'first_login': 0,
            'last_password_change': datetime.utcnow().isoformat()
        })
        self.model.add_password_history(identity_id, hashed, datetime.utcnow().isoformat())
        self.model.invalidate_all_sessions(identity_id)
        
        return True, []

    def request_mfa_challenge(self, identity_id, mfa_type):
        methods = self.model.get_mfa_methods(identity_id)
        method = next((m for m in methods if m['method_type'] == mfa_type), None)
        
        # Auto-setup for testing if not exists
        if not method:
            if mfa_type == "TOTP":
                secret = pyotp.random_base32()
                self.model.add_mfa_method(identity_id, "TOTP", secret)
                print(f"\n--- MOCK TOTP SETUP ---")
                print(f"Secret Key for Authenticator App: {secret}")
                print(f"-----------------------\n")
                method = {'secret': secret}
            elif mfa_type in ["SMS", "Email"]:
                self.model.add_mfa_method(identity_id, mfa_type, "TEMP")
                method = {'secret': 'TEMP'}
            elif mfa_type == "Question":
                import random
                questions = [
                    "What was the name of your first pet?",
                    "What is your mother's maiden name?",
                    "What city were you born in?",
                    "What was the name of your first school?",
                    "What was your childhood nickname?",
                    "What is your favorite book?",
                    "What was the make of your first car?",
                    "What is the name of your favorite teacher?",
                    "Where did you go on your favorite vacation?",
                    "What is the name of the street you grew up on?"
                ]
                q = random.choice(questions)
                hashed, _ = self.hash_password("hello") # The mock answer is 'hello'
                self.model.add_mfa_method(identity_id, "Question", f"{q}|{hashed}")
                method = {'secret': f"{q}|{hashed}"}
                
        if mfa_type in ["SMS", "Email"]:
            import random
            code = f"{random.randint(0, 99999999):08d}"
            conn = self.model._get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE mfa_methods SET secret = ? WHERE identity_id = ? AND method_type = ?", (code, identity_id, mfa_type))
            conn.commit()
            conn.close()
            
            if mfa_type == "Email":
                from config import SMTP_SERVER, SMTP_PORT, SENDER_EMAIL, SENDER_PASSWORD, DEMO_RECIPIENT_EMAIL
                import smtplib
                from email.mime.text import MIMEText
                from email.mime.multipart import MIMEMultipart

                # Get the user's actual personal email from the database
                identity_data = self.identity_model.get_identity(identity_id)
                recipient_email = identity_data['personal_email'] if identity_data and identity_data.get('personal_email') else DEMO_RECIPIENT_EMAIL
                user_name = f"{identity_data['first_name']} {identity_data['last_name']}" if identity_data else "User"

                if SENDER_PASSWORD and SENDER_PASSWORD != "your_app_password":
                    try:
                        msg = MIMEMultipart()
                        # Make the sender look legitimate
                        msg['From'] = f"IAM Security System <{SENDER_EMAIL}>"
                        # Make the 'To' field show the fake user's email so it looks like it went to them!
                        msg['To'] = f"{user_name} <{recipient_email}>"
                        msg['Subject'] = "Your IAM Verification Code"
                        
                        body = f"""Dear {user_name},
                        
A login attempt was made for your account (ID: {identity_id}).

Your 2FA verification code is: {code}

Please enter this code in the application to complete your login. This code will expire shortly.

If you did not attempt to log in, please contact the IT Administrator immediately, as your credentials may have been compromised.

Best regards,
University Identity & Access Management Team"""
                        msg.attach(MIMEText(body, 'plain'))
                        
                        print(f"Connecting to email server to send code to {recipient_email} (Routing to DEMO: {DEMO_RECIPIENT_EMAIL})...")
                        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
                        server.starttls()
                        server.login(SENDER_EMAIL, SENDER_PASSWORD)
                        # MAGIC: Send the email to the DEMO email, but leave the 'To' header as the fake email!
                        server.send_message(msg, to_addrs=[DEMO_RECIPIENT_EMAIL])
                        server.quit()
                        print(f"--- DEMO EMAIL ROUTED SUCCESSFULLY ---")
                    except Exception as e:
                        print(f"\n--- EMAIL FAILED TO SEND: {e} ---")
                        print(f"Fallback to terminal. Your code is: {code}\n")
                else:
                    print(f"\n--- MOCK EMAIL ---")
                    print(f"To configure REAL emails, edit config.py with your credentials.")
                    print(f"To User: {identity_id} ({recipient_email})")
                    print(f"Your verification code is: {code}")
                    print(f"----------------\n")
            else:
                print(f"\n--- MOCK SMS ---")
                print(f"To User: {identity_id}")
                print(f"Your verification code is: {code}")
                print(f"----------------\n")
                
            return f"An 8-digit verification code has been sent via {mfa_type}."
            
        elif mfa_type == "Question":
            parts = method['secret'].split('|')
            q = parts[0] if len(parts) > 1 else "What was your childhood nickname?"
            return f"Security Question: {q} (Hint: 'hello')"
            
        elif mfa_type == "TOTP":
            totp = pyotp.TOTP(method['secret'])
            current_code = totp.now()
            print(f"\n--- MOCK TOTP ---")
            print(f"To User: {identity_id}")
            print(f"Your Authenticator App currently shows: {current_code}")
            print(f"-----------------\n")
            return "Enter the 6-digit code from your Authenticator App (check your terminal)."

    def verify_mfa_and_login(self, identity_id, mfa_type, code, ip_address):
        creds = self.model.get_auth_credentials(identity_id)
        if not creds: return False, "User not found"
        
        methods = self.model.get_mfa_methods(identity_id)
        method = next((m for m in methods if m['method_type'] == mfa_type), None)
        
        if not method:
            return False, "MFA method not configured."
            
        is_valid = False
        if mfa_type == "TOTP":
            totp = pyotp.TOTP(method['secret'])
            is_valid = totp.verify(code)
        # Mock for SMS and Email and Questions
        elif mfa_type in ["SMS", "Email"]:
            is_valid = code == method['secret'] # Simplified for demo
        elif mfa_type == "Question":
            parts = method['secret'].split('|')
            hashed = parts[1] if len(parts) > 1 else parts[0]
            is_valid = self.check_password(code.lower(), hashed) # Answers are bcrypt hashed
            
        if is_valid:
            session_id = str(uuid.uuid4())
            expires = (datetime.utcnow() + timedelta(hours=12)).isoformat()
            self.model.create_session(session_id, identity_id, datetime.utcnow().isoformat(), expires, ip_address, creds['auth_level'])
            self.model.log_audit_event(datetime.utcnow().isoformat(), identity_id, "Login", True, ip_address, True, None, session_id)
            return True, {'session_id': session_id, 'identity_id': identity_id}
        else:
            self.model.log_audit_event(datetime.utcnow().isoformat(), identity_id, "MFA", False, ip_address, True, f"Invalid {mfa_type} code")
            return False, "Invalid verification code."
