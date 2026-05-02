# views/update_identity_dialog.py
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QComboBox, QFormLayout, QDateEdit, QMessageBox,
                               QGroupBox, QScrollArea, QWidget)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont, QColor, QPalette

from controllers.identity_controller import IdentityController
from config import ID_PREFIXES, STATUS_TRANSITIONS, PRIMARY_COLOR, PRIMARY_DARK_COLOR, ACCENT_COLOR, BACKGROUND_COLOR, SURFACE_COLOR, TEXT_COLOR, ERROR_COLOR
#                                                                                              ^^^^^^^^^^^^^^  Add this
class UpdateIdentityDialog(QDialog):
    def __init__(self, controller, identity_data, specific_data, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.identity_data = identity_data
        self.specific_data = specific_data
        self.setWindowTitle(f"Update Identity: {identity_data.get('id')}")
        self.setMinimumSize(600, 700)

        self._apply_material_theme()
        self._create_widgets()
        self._create_layout()
        self._connect_signals()
        self._populate_data()

    def _apply_material_theme(self):
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(BACKGROUND_COLOR))
        palette.setColor(QPalette.WindowText, QColor(TEXT_COLOR))
        palette.setColor(QPalette.Base, QColor(SURFACE_COLOR)) # Input fields
        palette.setColor(QPalette.Text, QColor(TEXT_COLOR)) # Default text color
        palette.setColor(QPalette.Button, QColor(PRIMARY_COLOR))
        palette.setColor(QPalette.ButtonText, QColor(TEXT_COLOR))
        self.setPalette(palette)

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {BACKGROUND_COLOR};
            }}
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 14px;
            }}
            QLineEdit, QDateEdit, QComboBox {{
                border: 1px solid #616161;
                border-radius: 4px;
                padding: 6px;
                background-color: {SURFACE_COLOR}; /* Use SURFACE_COLOR for input fields */
                color: {TEXT_COLOR};
            }}
            QPushButton {{
                background-color: {PRIMARY_COLOR};
                color: {TEXT_COLOR};
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {PRIMARY_DARK_COLOR};
            }}
            QGroupBox {{
                font-weight: bold;
                border: 1px solid {PRIMARY_DARK_COLOR};
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 20px;
                background-color: {BACKGROUND_COLOR};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 5px;
                color: {PRIMARY_COLOR};
                background-color: {BACKGROUND_COLOR};
            }}
        """)

    def _create_widgets(self):
        # Common Data
        self.id_label = QLineEdit()
        self.id_label.setReadOnly(True) # ID cannot be changed

        self.type_label = QLineEdit()
        self.type_label.setReadOnly(True) # Type cannot be changed after creation

        self.first_name_input = QLineEdit()
        self.last_name_input = QLineEdit()
        self.dob_input = QDateEdit(calendarPopup=True)
        self.dob_input.setDisplayFormat("yyyy-MM-dd")
        self.pob_input = QLineEdit()
        self.nationality_input = QLineEdit()
        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["", "Male", "Female", "Other", "Prefer not to say"])
        self.email_input = QLineEdit()
        self.phone_input = QLineEdit()

        self.status_combo = QComboBox()
        self.status_combo.addItems(list(STATUS_TRANSITIONS.keys()))

        # Specific Data - Student
        self.stu_national_id_input = QLineEdit()
        self.stu_diploma_input = QLineEdit()
        self.stu_major_input = QLineEdit()
        self.stu_entry_year_input = QLineEdit()
        self.stu_academic_status_combo = QComboBox()
        self.stu_academic_status_combo.addItems(["", "active", "suspended", "graduated", "expelled"])
        self.stu_faculty_dept_input = QLineEdit()
        self.stu_group_input = QLineEdit()
        self.stu_scholarship_combo = QComboBox()
        self.stu_scholarship_combo.addItems(["", "yes", "no"])

        # Specific Data - Faculty
        self.fac_rank_input = QLineEdit()
        self.fac_employment_category_input = QLineEdit()
        self.fac_appointment_start_date_input = QDateEdit(calendarPopup=True)
        self.fac_appointment_start_date_input.setDisplayFormat("yyyy-MM-dd")
        self.fac_primary_dept_input = QLineEdit()
        self.fac_secondary_depts_input = QLineEdit()
        self.fac_office_input = QLineEdit()
        self.fac_phd_institution_input = QLineEdit()
        self.fac_research_areas_input = QLineEdit()
        self.fac_habilitation_combo = QComboBox()
        self.fac_habilitation_combo.addItems(["", "yes", "no"])
        self.fac_contract_type_input = QLineEdit()
        self.fac_contract_start_date_input = QDateEdit(calendarPopup=True)
        self.fac_contract_start_date_input.setDisplayFormat("yyyy-MM-dd")
        self.fac_contract_end_date_input = QDateEdit(calendarPopup=True)
        self.fac_contract_end_date_input.setDisplayFormat("yyyy-MM-dd")
        self.fac_teaching_hours_input = QLineEdit()

        # Specific Data - Staff
        self.staff_assigned_dept_input = QLineEdit()
        self.staff_job_title_input = QLineEdit()
        self.staff_grade_input = QLineEdit()
        self.staff_entry_date_input = QDateEdit(calendarPopup=True)
        self.staff_entry_date_input.setDisplayFormat("yyyy-MM-dd")

        self.save_button = QPushButton("Save Changes")
        self.cancel_button = QPushButton("Cancel")

        # Group boxes for specific data
        self.student_group_box = QGroupBox("Student Specific Data")
        self.faculty_group_box = QGroupBox("Faculty Specific Data")
        self.staff_group_box = QGroupBox("Staff Specific Data")

    def _create_layout(self):
        main_layout = QVBoxLayout(self)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)

        # Common Data Form
        common_form_layout = QFormLayout()
        common_form_layout.addRow("ID:", self.id_label)
        common_form_layout.addRow("Identity Type:", self.type_label)
        common_form_layout.addRow("First Name:", self.first_name_input)
        common_form_layout.addRow("Last Name:", self.last_name_input)
        common_form_layout.addRow("Date of Birth:", self.dob_input)
        common_form_layout.addRow("Place of Birth:", self.pob_input)
        common_form_layout.addRow("Nationality:", self.nationality_input)
        common_form_layout.addRow("Gender:", self.gender_combo)
        common_form_layout.addRow("Personal Email:", self.email_input)
        common_form_layout.addRow("Phone Number:", self.phone_input)
        common_form_layout.addRow("Status:", self.status_combo)

        common_group_box = QGroupBox("Common Identity Data")
        common_group_box.setLayout(common_form_layout)
        scroll_layout.addWidget(common_group_box)

        # Student Specific Form
        student_form_layout = QFormLayout(self.student_group_box)
        student_form_layout.addRow("National ID Number:", self.stu_national_id_input)
        student_form_layout.addRow("High School Diploma:", self.stu_diploma_input)
        student_form_layout.addRow("Chosen Major/Program:", self.stu_major_input)
        student_form_layout.addRow("Entry Year:", self.stu_entry_year_input)
        student_form_layout.addRow("Academic Status:", self.stu_academic_status_combo)
        student_form_layout.addRow("Faculty & Department:", self.stu_faculty_dept_input)
        student_form_layout.addRow("Student Group:", self.stu_group_input)
        student_form_layout.addRow("Scholarship Status:", self.stu_scholarship_combo)
        scroll_layout.addWidget(self.student_group_box)

        # Faculty Specific Form
        faculty_form_layout = QFormLayout(self.faculty_group_box)
        faculty_form_layout.addRow("Rank:", self.fac_rank_input)
        faculty_form_layout.addRow("Employment Category:", self.fac_employment_category_input)
        faculty_form_layout.addRow("Appointment Start Date:", self.fac_appointment_start_date_input)
        faculty_form_layout.addRow("Primary Department:", self.fac_primary_dept_input)
        faculty_form_layout.addRow("Secondary Departments:", self.fac_secondary_depts_input)
        faculty_form_layout.addRow("Office:", self.fac_office_input)
        faculty_form_layout.addRow("PhD Institution:", self.fac_phd_institution_input)
        faculty_form_layout.addRow("Research Areas:", self.fac_research_areas_input)
        faculty_form_layout.addRow("Habilitation to Supervise Research:", self.fac_habilitation_combo)
        faculty_form_layout.addRow("Contract Type:", self.fac_contract_type_input)
        faculty_form_layout.addRow("Contract Start Date:", self.fac_contract_start_date_input)
        faculty_form_layout.addRow("Contract End Date:", self.fac_contract_end_date_input)
        faculty_form_layout.addRow("Teaching Hours:", self.fac_teaching_hours_input)
        scroll_layout.addWidget(self.faculty_group_box)

        # Staff Specific Form
        staff_form_layout = QFormLayout(self.staff_group_box)
        staff_form_layout.addRow("Assigned Department/Service:", self.staff_assigned_dept_input)
        staff_form_layout.addRow("Job Title:", self.staff_job_title_input)
        staff_form_layout.addRow("Grade:", self.staff_grade_input)
        staff_form_layout.addRow("Date of Entry to University:", self.staff_entry_date_input)
        scroll_layout.addWidget(self.staff_group_box)

        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)

        # Dialog Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        button_layout.addStretch()
        main_layout.addLayout(button_layout)

    def _connect_signals(self):
        self.save_button.clicked.connect(self._update_identity)
        self.cancel_button.clicked.connect(self.reject)
        # Status combo box logic (cannot directly transition)
        self.status_combo.currentIndexChanged.connect(self._validate_status_transition)
        
        # --- NEW DEMAND --- Real-time validation signals
        self.first_name_input.textChanged.connect(self._validate_realtime)
        self.last_name_input.textChanged.connect(self._validate_realtime)
        self.email_input.textChanged.connect(self._validate_realtime)
        self.phone_input.textChanged.connect(self._validate_realtime)

    # --- NEW DEMAND --- Real-time field validation
    def _validate_realtime(self):
        import re
        valid_style = f"border: 1px solid #4CAF50; background-color: {SURFACE_COLOR};"
        invalid_style = f"border: 1px solid {ERROR_COLOR}; background-color: {SURFACE_COLOR};"

        # First Name
        if len(self.first_name_input.text().strip()) >= 2:
            self.first_name_input.setStyleSheet(valid_style)
        else:
            self.first_name_input.setStyleSheet(invalid_style)

        # Last Name
        if len(self.last_name_input.text().strip()) >= 2:
            self.last_name_input.setStyleSheet(valid_style)
        else:
            self.last_name_input.setStyleSheet(invalid_style)

        # Email
        email = self.email_input.text().strip()
        if re.match(r"[^@]+@[^@]+\.[^@]+", email):
            self.email_input.setStyleSheet(valid_style)
        else:
            self.email_input.setStyleSheet(invalid_style)

        # Phone Number
        phone = self.phone_input.text().strip()
        if not phone or re.match(r"^\d+$", phone):
            self.phone_input.setStyleSheet(valid_style)
        else:
            self.phone_input.setStyleSheet(invalid_style)


    def _populate_data(self):
        # Common Data
        self.id_label.setText(self.identity_data.get('id', ''))
        self.type_label.setText(self.identity_data.get('type', ''))
        self.first_name_input.setText(self.identity_data.get('first_name', ''))
        self.last_name_input.setText(self.identity_data.get('last_name', ''))
        self.dob_input.setDate(QDate.fromString(self.identity_data.get('date_of_birth', '2000-01-01'), "yyyy-MM-dd"))
        self.pob_input.setText(self.identity_data.get('place_of_birth', ''))
        self.nationality_input.setText(self.identity_data.get('nationality', ''))
        self.gender_combo.setCurrentText(self.identity_data.get('gender', ''))
        self.email_input.setText(self.identity_data.get('personal_email', ''))
        self.phone_input.setText(self.identity_data.get('phone_number', ''))
        self.status_combo.setCurrentText(self.identity_data.get('status', ''))
        self._show_appropriate_specific_fields() # Show specific fields based on type

        # Specific Data
        identity_type = self.identity_data.get('type')
        if identity_type in ["Student", "PhD Student"] and self.specific_data:
            self.stu_national_id_input.setText(self.specific_data.get('national_id_number', ''))
            self.stu_diploma_input.setText(self.specific_data.get('high_school_diploma', ''))
            self.stu_major_input.setText(self.specific_data.get('chosen_major_program', ''))
            self.stu_entry_year_input.setText(str(self.specific_data.get('entry_year', '')))
            self.stu_academic_status_combo.setCurrentText(self.specific_data.get('academic_status', ''))
            self.stu_faculty_dept_input.setText(self.specific_data.get('faculty_and_department', ''))
            self.stu_group_input.setText(self.specific_data.get('student_group', ''))
            self.stu_scholarship_combo.setCurrentText(self.specific_data.get('scholarship_status', ''))
        elif identity_type == "Faculty" and self.specific_data:
            self.fac_rank_input.setText(self.specific_data.get('rank', ''))
            self.fac_employment_category_input.setText(self.specific_data.get('employment_category', ''))
            self.fac_appointment_start_date_input.setDate(QDate.fromString(self.specific_data.get('appointment_start_date', '2000-01-01'), "yyyy-MM-dd"))
            self.fac_primary_dept_input.setText(self.specific_data.get('primary_department', ''))
            self.fac_secondary_depts_input.setText(self.specific_data.get('secondary_departments', ''))
            self.fac_office_input.setText(self.specific_data.get('office', ''))
            self.fac_phd_institution_input.setText(self.specific_data.get('phd_institution', ''))
            self.fac_research_areas_input.setText(self.specific_data.get('research_areas', ''))
            self.fac_habilitation_combo.setCurrentText(self.specific_data.get('habilitation_to_supervise_research', ''))
            self.fac_contract_type_input.setText(self.specific_data.get('contract_type', ''))
            self.fac_contract_start_date_input.setDate(QDate.fromString(self.specific_data.get('contract_start_date', '2000-01-01'), "yyyy-MM-dd"))
            self.fac_contract_end_date_input.setDate(QDate.fromString(self.specific_data.get('contract_end_date', '2000-01-01'), "yyyy-MM-dd"))
            self.fac_teaching_hours_input.setText(str(self.specific_data.get('teaching_hours', '')))
        elif identity_type in ["Staff", "Temporary", "IT Admin"] and self.specific_data:
            self.staff_assigned_dept_input.setText(self.specific_data.get('assigned_department_service', ''))
            self.staff_job_title_input.setText(self.specific_data.get('job_title', ''))
            self.staff_grade_input.setText(self.specific_data.get('grade', ''))
            self.staff_entry_date_input.setDate(QDate.fromString(self.specific_data.get('date_of_entry_to_university', '2000-01-01'), "yyyy-MM-dd"))
            
        self._validate_realtime() # Initial validation state


    def _show_appropriate_specific_fields(self):
        selected_type = self.identity_data.get('type')
        self.student_group_box.setVisible(False)
        self.faculty_group_box.setVisible(False)
        self.staff_group_box.setVisible(False)

        if selected_type in ["Student", "PhD Student"]:
            self.student_group_box.setVisible(True)
        elif selected_type == "Faculty":
            self.faculty_group_box.setVisible(True)
        elif selected_type in ["Staff", "Temporary", "IT Admin"]:
            self.staff_group_box.setVisible(True)

    def _get_common_data_to_update(self):
        updated_data = {}
        # Only include fields that might have changed
        if self.first_name_input.text().strip() != self.identity_data.get('first_name', ''):
            updated_data['first_name'] = self.first_name_input.text().strip()
        if self.last_name_input.text().strip() != self.identity_data.get('last_name', ''):
            updated_data['last_name'] = self.last_name_input.text().strip()
        if self.dob_input.date().toString("yyyy-MM-dd") != self.identity_data.get('date_of_birth', ''):
            updated_data['date_of_birth'] = self.dob_input.date().toString("yyyy-MM-dd")
        if self.pob_input.text().strip() != self.identity_data.get('place_of_birth', ''):
            updated_data['place_of_birth'] = self.pob_input.text().strip() or None
        if self.nationality_input.text().strip() != self.identity_data.get('nationality', ''):
            updated_data['nationality'] = self.nationality_input.text().strip() or None
        if self.gender_combo.currentText() != self.identity_data.get('gender', ''):
            updated_data['gender'] = self.gender_combo.currentText() or None
        if self.email_input.text().strip() != self.identity_data.get('personal_email', ''):
            updated_data['personal_email'] = self.email_input.text().strip()
        if self.phone_input.text().strip() != self.identity_data.get('phone_number', ''):
            updated_data['phone_number'] = self.phone_input.text().strip() or None
        # Status is handled separately by change_identity_status
        return updated_data

    def _get_specific_data_to_update(self):
        selected_type = self.identity_data.get('type')
        updated_specific_data = {}

        if selected_type in ["Student", "PhD Student"] and self.specific_data:
            if self.stu_national_id_input.text().strip() != self.specific_data.get('national_id_number', ''):
                updated_specific_data['national_id_number'] = self.stu_national_id_input.text().strip() or None
            if self.stu_diploma_input.text().strip() != self.specific_data.get('high_school_diploma', ''):
                updated_specific_data['high_school_diploma'] = self.stu_diploma_input.text().strip() or None
            if self.stu_major_input.text().strip() != self.specific_data.get('chosen_major_program', ''):
                updated_specific_data['chosen_major_program'] = self.stu_major_input.text().strip() or None
            if str(self.stu_entry_year_input.text().strip()) != str(self.specific_data.get('entry_year', '')):
                updated_specific_data['entry_year'] = int(self.stu_entry_year_input.text().strip()) if self.stu_entry_year_input.text().strip().isdigit() else None
            if self.stu_academic_status_combo.currentText() != self.specific_data.get('academic_status', ''):
                updated_specific_data['academic_status'] = self.stu_academic_status_combo.currentText() or None
            if self.stu_faculty_dept_input.text().strip() != self.specific_data.get('faculty_and_department', ''):
                updated_specific_data['faculty_and_department'] = self.stu_faculty_dept_input.text().strip() or None
            if self.stu_group_input.text().strip() != self.specific_data.get('student_group', ''):
                updated_specific_data['student_group'] = self.stu_group_input.text().strip() or None
            if self.stu_scholarship_combo.currentText() != self.specific_data.get('scholarship_status', ''):
                updated_specific_data['scholarship_status'] = self.stu_scholarship_combo.currentText() or None

        elif selected_type == "Faculty" and self.specific_data:
            if self.fac_rank_input.text().strip() != self.specific_data.get('rank', ''):
                updated_specific_data['rank'] = self.fac_rank_input.text().strip() or None
            if self.fac_employment_category_input.text().strip() != self.specific_data.get('employment_category', ''):
                updated_specific_data['employment_category'] = self.fac_employment_category_input.text().strip() or None
            if self.fac_appointment_start_date_input.date().toString("yyyy-MM-dd") != self.specific_data.get('appointment_start_date', ''):
                updated_specific_data['appointment_start_date'] = self.fac_appointment_start_date_input.date().toString("yyyy-MM-dd") or None
            if self.fac_primary_dept_input.text().strip() != self.specific_data.get('primary_department', ''):
                updated_specific_data['primary_department'] = self.fac_primary_dept_input.text().strip() or None
            if self.fac_secondary_depts_input.text().strip() != self.specific_data.get('secondary_departments', ''):
                updated_specific_data['secondary_departments'] = self.fac_secondary_depts_input.text().strip() or None
            if self.fac_office_input.text().strip() != self.specific_data.get('office', ''):
                updated_specific_data['office'] = self.fac_office_input.text().strip() or None
            if self.fac_phd_institution_input.text().strip() != self.specific_data.get('phd_institution', ''):
                updated_specific_data['phd_institution'] = self.fac_phd_institution_input.text().strip() or None
            if self.fac_research_areas_input.text().strip() != self.specific_data.get('research_areas', ''):
                updated_specific_data['research_areas'] = self.fac_research_areas_input.text().strip() or None
            if self.fac_habilitation_combo.currentText() != self.specific_data.get('habilitation_to_supervise_research', ''):
                updated_specific_data['habilitation_to_supervise_research'] = self.fac_habilitation_combo.currentText() or None
            if self.fac_contract_type_input.text().strip() != self.specific_data.get('contract_type', ''):
                updated_specific_data['contract_type'] = self.fac_contract_type_input.text().strip() or None
            if self.fac_contract_start_date_input.date().toString("yyyy-MM-dd") != self.specific_data.get('contract_start_date', ''):
                updated_specific_data['contract_start_date'] = self.fac_contract_start_date_input.date().toString("yyyy-MM-dd") or None
            if self.fac_contract_end_date_input.date().toString("yyyy-MM-dd") != self.specific_data.get('contract_end_date', ''):
                updated_specific_data['contract_end_date'] = self.fac_contract_end_date_input.date().toString("yyyy-MM-dd") or None
            if str(self.fac_teaching_hours_input.text().strip()) != str(self.specific_data.get('teaching_hours', '')):
                updated_specific_data['teaching_hours'] = int(self.fac_teaching_hours_input.text().strip()) if self.fac_teaching_hours_input.text().strip().isdigit() else None

        elif selected_type in ["Staff", "Temporary", "IT Admin"] and self.specific_data:
            if self.staff_assigned_dept_input.text().strip() != self.specific_data.get('assigned_department_service', ''):
                updated_specific_data['assigned_department_service'] = self.staff_assigned_dept_input.text().strip() or None
            if self.staff_job_title_input.text().strip() != self.specific_data.get('job_title', ''):
                updated_specific_data['job_title'] = self.staff_job_title_input.text().strip() or None
            if self.staff_grade_input.text().strip() != self.specific_data.get('grade', ''):
                updated_specific_data['grade'] = self.staff_grade_input.text().strip() or None
            if self.staff_entry_date_input.date().toString("yyyy-MM-dd") != self.specific_data.get('date_of_entry_to_university', ''):
                updated_specific_data['date_of_entry_to_university'] = self.staff_entry_date_input.date().toString("yyyy-MM-dd") or None
        return updated_specific_data

    def _validate_status_transition(self):
        current_status = self.identity_data.get('status')
        selected_status = self.status_combo.currentText()

        if current_status == selected_status:
            return True # No change, validation passes

        allowed_transitions = STATUS_TRANSITIONS.get(current_status, [])
        if selected_status not in allowed_transitions:
            QMessageBox.warning(self, "Invalid Status Transition",
                                f"Cannot transition from '{current_status}' to '{selected_status}'. "
                                f"Allowed transitions for '{current_status}': {', '.join(allowed_transitions) if allowed_transitions else 'None'}.")
            self.status_combo.setCurrentText(current_status) # Revert to original status
            return False
        return True

    def _update_identity(self):
        if not self._validate_status_transition():
            return

        identity_id = self.identity_data['id']
        common_data_to_update = self._get_common_data_to_update()
        specific_data_to_update = self._get_specific_data_to_update()

        # Update common fields (excluding status, which is handled separately)
        update_errors = self.controller.update_identity(identity_id, common_data_to_update, specific_data_to_update)

        # Handle status change separately if it's different
        new_status = self.status_combo.currentText()
        if new_status != self.identity_data.get('status'):
            status_errors = self.controller.change_identity_status(identity_id, new_status)
            if status_errors:
                update_errors.extend(status_errors)

        if not update_errors:
            QMessageBox.information(self, "Success", "Identity updated successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Update Error", "\n".join(update_errors))