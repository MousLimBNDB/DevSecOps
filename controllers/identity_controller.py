# controllers/identity_controller.py
import re
from datetime import datetime, date
from models.identity_model import IdentityModel
from config import ID_PREFIXES, STATUS_TRANSITIONS

# --- NEW DEMAND --- Authentication Controller Import
from controllers.auth_controller import AuthController

class IdentityController:
    def __init__(self):
        self.model = IdentityModel()
        self.current_emails = self.model.get_emails() # Cache for uniqueness check
        
        self.auth_controller = AuthController()

    def _generate_id(self, identity_type):
        prefix = ID_PREFIXES.get(identity_type)
        if not prefix:
            raise ValueError("Invalid identity type for ID generation.")

        current_year = datetime.now().year
        last_number = self.model.get_last_id_number(prefix, current_year)
        next_number = last_number + 1
        # Format: [TYPE][YEAR][NUMBER] e.g., STU202400001
        return f"{prefix}{current_year}{next_number:05d}" # 5-digit padding

    def _validate_common_data(self, data, is_update=False):
        errors = []

        if not is_update or ('first_name' in data and data['first_name']):
            if not data.get('first_name') or len(data['first_name']) < 2:
                errors.append("First name must have at least 2 characters.")
        if not is_update or ('last_name' in data and data['last_name']):
            if not data.get('last_name') or len(data['last_name']) < 2:
                errors.append("Last name must have at least 2 characters.")

        if not is_update or ('personal_email' in data and data['personal_email']):
            email = data.get('personal_email', '').lower()
            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                errors.append("Email must be valid.")
            elif email in self.current_emails and not (is_update and email == data.get('original_email')):
                # For update, allow if email is unchanged for this identity
                errors.append("Email must be unique.")

        if not is_update or ('phone_number' in data and data['phone_number']):
            phone = data.get('phone_number', '')
            if phone and not re.match(r"^\d+$", phone):
                errors.append("Phone number must contain only digits.")

        if not is_update or ('date_of_birth' in data and data['date_of_birth']):
            dob_str = data.get('date_of_birth')
            if dob_str:
                try:
                    dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
                    if dob > date.today():
                        errors.append("Date of birth cannot be in the future.")
                    if data.get('type') in ["Student", "PhD Student"] and (date.today().year - dob.year < 16):
                        errors.append("Minimum age for students is 16.")
                except ValueError:
                    errors.append("Invalid date of birth format. Use YYYY-MM-DD.")
            elif not is_update: # Only mandatory during creation
                 errors.append("Date of birth is a mandatory field.")


        # Check for empty mandatory fields (simplified, customize as needed)
        mandatory_fields = ['first_name', 'last_name', 'personal_email', 'date_of_birth', 'type']
        if not is_update:
            for field in mandatory_fields:
                if not data.get(field):
                    errors.append(f"{field.replace('_', ' ').capitalize()} is a mandatory field.")
            
            # --- NEW DEMAND --- Duplicate Check (Name + Date of Birth)
            if not errors and data.get('first_name') and data.get('last_name') and data.get('date_of_birth'):
                if self.model.check_duplicate_name_dob(data['first_name'], data['last_name'], data['date_of_birth']):
                    errors.append("An identity with this First Name, Last Name, and Date of Birth already exists.")

        return errors

    def create_new_identity(self, identity_type, common_data, specific_data):
        common_data['type'] = identity_type
        common_data['status'] = 'Pending'
        common_data['creation_date'] = date.today().isoformat()

        validation_errors = self._validate_common_data(common_data)
        if validation_errors:
            return None, validation_errors

        try:
            new_id = self._generate_id(identity_type)
            common_data['id'] = new_id

            success = self.model.create_identity(common_data, specific_data)
            if success:
                self.current_emails.add(common_data['personal_email'].lower()) # Update cache
                
                # --- NEW DEMAND --- Setup User Credentials
                temp_pwd = self.auth_controller.setup_user_credentials(new_id, identity_type, specific_data)
                
                # --- NEW DEMAND --- Confirmation Email Sending (Modified)
                self._send_confirmation_email(common_data['personal_email'], new_id, common_data['first_name'], temp_pwd)
                return new_id, []
            else:
                return None, ["Failed to save identity to the database."]
        except ValueError as e:
            return None, [str(e)]
        except Exception as e:
            return None, [f"An unexpected error occurred: {e}"]

    def _send_confirmation_email(self, email, identity_id, first_name, temp_pwd=None):
        # In a real system, this would use smtplib or an email API
        print(f"--- MOCK EMAIL ---")
        print(f"To: {email}")
        print(f"Subject: Welcome to the University IAM System")
        print(f"Body: Hello {first_name},\nYour identity has been created successfully. Your ID is: {identity_id}.")
        if temp_pwd:
            print(f"Your Temporary Password is: {temp_pwd}")
        print(f"Status: Pending verification.")
        print(f"------------------")

    def get_identity_details(self, identity_id):
        identity = self.model.get_identity(identity_id)
        if not identity:
            return None, None
        specific_data = self.model.get_specific_data(identity_id, identity['type'])
        return identity, specific_data

    def search_identities(self, query, filters=None):
        return self.model.search_identities(query, filters)

    def update_identity(self, identity_id, new_common_data, new_specific_data=None):
        existing_identity, _ = self.get_identity_details(identity_id)
        if not existing_identity:
            return ["Identity not found."]

        # Combine existing data with new data for validation context
        data_for_validation = existing_identity.copy()
        data_for_validation.update(new_common_data)
        data_for_validation['original_email'] = existing_identity['personal_email'].lower() # For unique email check

        validation_errors = self._validate_common_data(data_for_validation, is_update=True)
        if validation_errors:
            return validation_errors

        success = self.model.update_identity(identity_id, new_common_data, new_specific_data)
        if success:
            # If email changed, update cache
            if 'personal_email' in new_common_data and new_common_data['personal_email'].lower() != data_for_validation['original_email']:
                self.current_emails.discard(data_for_validation['original_email'])
                self.current_emails.add(new_common_data['personal_email'].lower())
            
            # --- NEW DEMAND --- Modification History Logging
            modified_fields = {}
            if new_common_data: modified_fields.update(new_common_data)
            if new_specific_data: modified_fields.update(new_specific_data)
            if modified_fields:
                self.model.log_modification(identity_id, modified_fields)
                
            return []
        else:
            return ["Failed to update identity."]

    def change_identity_status(self, identity_id, new_status):
        identity, _ = self.get_identity_details(identity_id)
        if not identity:
            return ["Identity not found."]

        current_status = identity['status']
        allowed_transitions = STATUS_TRANSITIONS.get(current_status, [])

        if new_status not in allowed_transitions:
            return [f"Cannot transition from '{current_status}' to '{new_status}'."]

        success = self.model.update_identity_status(identity_id, new_status)
        if success:
            # --- NEW DEMAND --- Modification History Logging
            self.model.log_modification(identity_id, {'status': new_status})
            return []
        else:
            return ["Failed to update identity status."]

    def deactivate_identity(self, identity_id):
        return self.change_identity_status(identity_id, 'Inactive')

    def get_all_identities(self):
        return self.model.get_all_identities()