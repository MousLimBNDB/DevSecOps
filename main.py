# main.py
import sys
from PySide6.QtWidgets import QApplication, QDialog
from views.main_window import MainWindow
from views.login_dialog import LoginDialog
from views.first_login_dialog import FirstLoginDialog
from views.mfa_dialog import MFADialog
from controllers.identity_controller import IdentityController
from faker import Faker
import random
from datetime import datetime, timedelta

def generate_fake_data(controller, num_students=5, num_faculty=2, num_staff=2):
    fake = Faker("fr_DZ")
    today = datetime.now().date()

    print("Generating fake students...")
    for _ in range(num_students):
        first_name = fake.first_name()
        last_name = fake.last_name()
        dob = fake.date_of_birth(minimum_age=18, maximum_age=30).isoformat()
        email = f"{first_name.lower()}.{last_name.lower()}{random.randint(1,100)}@{fake.free_email_domain()}"
        phone = fake.numerify('##########')

        common_data = {
            'first_name': first_name,
            'last_name': last_name,
            'date_of_birth': dob,
            'place_of_birth': fake.city(),
            'nationality': random.choice(['Algerian', 'French', 'Tunisian', 'Nigerian', 'Omani', 'Lebasnes', 'Saudi']),
            'gender': random.choice(["Male", "Female"]),
            'personal_email': email,
            'phone_number': phone,
        }
        specific_data = {
            'national_id_number': fake.ssn(),
            'high_school_diploma': random.choice(["Science", "Math", "Technical", "Literature"]) + " Diploma",
            'chosen_major_program': fake.word().capitalize() + " Studies",
            'entry_year': random.randint(today.year - 4, today.year),
            'academic_status': random.choice(["active", "suspended", "graduated"]),
            'faculty_and_department': fake.word().capitalize() + " Faculty, " + fake.word().capitalize() + " Dept",
            'student_group': fake.bothify(text='Group ##?'),
            'scholarship_status': random.choice(["yes", "no"]),
        }
        identity_type = random.choice(["Student", "PhD Student"]) # Include PhD students here
        new_id, errors = controller.create_new_identity(identity_type, common_data, specific_data)
        if errors:
            print(f"Error creating student: {errors}")
        else:
            # Change some to Active
            if random.random() < 0.8:
                controller.change_identity_status(new_id, "Active")
            print(f"Created student: {new_id}")

    print("Generating fake faculty members...")
    for _ in range(num_faculty):
        first_name = fake.first_name()
        last_name = fake.last_name()
        dob = fake.date_of_birth(minimum_age=30, maximum_age=60).isoformat()
        email = f"{first_name.lower()}.{last_name.lower()}{random.randint(1,100)}@{fake.free_email_domain()}"
        phone = fake.numerify('##########')

        common_data = {
            'first_name': first_name,
            'last_name': last_name,
            'date_of_birth': dob,
            'place_of_birth': fake.city(),
            'nationality': fake.country(),
            'gender': random.choice(["Male", "Female", "Other"]),
            'personal_email': email,
            'phone_number': phone,
        }
        specific_data = {
            'rank': random.choice(["Professor", "Associate Prof", "Assistant Prof"]),
            'employment_category': random.choice(["Tenured", "Adjunct/Part-time"]),
            'appointment_start_date': (today - timedelta(days=random.randint(365, 365*20))).isoformat(),
            'primary_department': fake.word().capitalize() + " Department",
            'secondary_departments': fake.word().capitalize() + " Department" if random.random() < 0.3 else None,
            'office': fake.bothify(text='Building #-##'),
            'phd_institution': fake.company() + " University",
            'research_areas': fake.sentence(nb_words=4),
            'habilitation_to_supervise_research': random.choice(["yes", "no"]),
            'contract_type': random.choice(["Permanent", "Temporary"]),
            'contract_start_date': (today - timedelta(days=random.randint(1, 365*10))).isoformat(),
            'contract_end_date': (today + timedelta(days=random.randint(365, 365*5))).isoformat(),
            'teaching_hours': random.randint(5, 20),
        }
        new_id, errors = controller.create_new_identity("Faculty", common_data, specific_data)
        if errors:
            print(f"Error creating faculty: {errors}")
        else:
            controller.change_identity_status(new_id, "Active") # Faculty are usually active
            print(f"Created faculty: {new_id}")

    print("Generating fake staff members...")
    for _ in range(num_staff):
        first_name = fake.first_name()
        last_name = fake.last_name()
        dob = fake.date_of_birth(minimum_age=22, maximum_age=50).isoformat()
        email = f"{first_name.lower()}.{last_name.lower()}{random.randint(1,100)}@{fake.free_email_domain()}"
        phone = fake.numerify('##########')

        common_data = {
            'first_name': first_name,
            'last_name': last_name,
            'date_of_birth': dob,
            'place_of_birth': fake.city(),
            'nationality': fake.country(),
            'gender': random.choice(["Male", "Female", "Other"]),
            'personal_email': email,
            'phone_number': phone,
        }
        specific_data = {
            'assigned_department_service': fake.word().capitalize() + " Services",
            'job_title': fake.job(),
            'grade': random.choice(["A1", "B2", "C3", "D4"]),
            'date_of_entry_to_university': (today - timedelta(days=random.randint(1, 365*10))).isoformat(),
        }
        identity_type = random.choice(["Staff", "Temporary"])
        new_id, errors = controller.create_new_identity(identity_type, common_data, specific_data)
        if errors:
            print(f"Error creating staff: {errors}")
        else:
            controller.change_identity_status(new_id, "Active")
            print(f"Created staff: {new_id}")
    print("Fake data generation complete.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    controller = IdentityController()

    # Generate some fake data for testing (optional)
    # Uncomment the line below to generate fake data every time the app starts
    # Note: If you run this multiple times, it will keep adding new fake identities.
    # To start with a fresh database, delete university_iam/database/university.db
    # generate_fake_data(controller, num_students=10, num_faculty=5, num_staff=5)

    # --- NEW DEMAND --- Login/Logout Loop
    while True:
        # Login Flow loop
        while True:
            login_dialog = LoginDialog(controller.auth_controller)
            if login_dialog.exec() != QDialog.Accepted:
                sys.exit(0) # User cancelled login
                
            session_data = login_dialog.session_data
            identity_id = session_data['identity_id']
            
            if session_data['status'] == 'FIRST_LOGIN':
                first_login = FirstLoginDialog(controller.auth_controller, identity_id)
                if first_login.exec() != QDialog.Accepted:
                    sys.exit(0)
                continue # Re-authenticate after password change
                
            if session_data['status'] == 'MFA_REQUIRED':
                mfa_dialog = MFADialog(controller.auth_controller, identity_id, session_data['auth_level'])
                if mfa_dialog.exec() != QDialog.Accepted:
                    sys.exit(0)
                
            break # Login successful

        window = MainWindow(controller, identity_id)
        window.logout_requested = False # Initialize flag
        window.show()
        app.exec()
        
        if not window.logout_requested:
            sys.exit(0)
        # If logout_requested is True, the loop will restart at LoginDialog