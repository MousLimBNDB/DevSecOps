# views/create_identity_dialog.py
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QComboBox, QFormLayout, QDateEdit, QMessageBox,
                               QGroupBox, QScrollArea, QWidget)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont, QColor, QPalette

from controllers.identity_controller import IdentityController
from config import ID_PREFIXES, PRIMARY_COLOR, PRIMARY_DARK_COLOR, ACCENT_COLOR, BACKGROUND_COLOR, SURFACE_COLOR, TEXT_COLOR, ERROR_COLOR
#                                                                           ^^^^^^^^^^^^^^  Add this
class CreateIdentityDialog(QDialog):
    def __init__(self, controller, parent=None, prefill_data=None):
        super().__init__(parent)
        self.controller = controller
        self.prefill_data = prefill_data
        self.setWindowTitle("Create New Identity")
        self.setMinimumSize(600, 700) # Increased minimum size

        self._apply_material_theme()
        self._create_widgets()
        self._create_layout()
        self._connect_signals()

        if self.prefill_data:
            self.setWindowTitle(f"Add New Role for {self.prefill_data.get('first_name')} {self.prefill_data.get('last_name')}")
            self._populate_prefill_data()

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
                border: 1px solid {PRIMARY_DARK_COLOR}; /* Darker border for group box */
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 20px;
                background-color: {BACKGROUND_COLOR}; /* Keep group box background same as dialog for consistency */
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 5px;
                color: {PRIMARY_COLOR}; /* Use PRIMARY_COLOR for group box title */
                background-color: {BACKGROUND_COLOR}; /* Match dialog background */
            }}
        """)

    def _create_widgets(self):
        # Common Data
        self.type_combo = QComboBox()
        self.type_combo.addItems(list(ID_PREFIXES.keys()))

        self.first_name_input = QLineEdit()
        self.last_name_input = QLineEdit()
        self.dob_input = QDateEdit(calendarPopup=True)
        self.dob_input.setDate(QDate.currentDate().addYears(-18)) # Default to 18 years ago
        self.dob_input.setDisplayFormat("yyyy-MM-dd")
        self.pob_input = QLineEdit()
        self.nationality_input = QLineEdit()
        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["", "Male", "Female"])
        self.email_input = QLineEdit()
        self.phone_input = QLineEdit()

        # Specific Data - Student
        self.stu_national_id_input = QLineEdit()
        self.stu_diploma_input = QLineEdit()
        self.stu_major_input = QLineEdit()
        self.stu_entry_year_input = QLineEdit(str(QDate.currentDate().year()))
        self.stu_status_combo = QComboBox()
        self.stu_status_combo.addItems(["", "active", "suspended", "graduated", "expelled"])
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

        self.submit_button = QPushButton("Create Identity")
        self.cancel_button = QPushButton("Cancel")

        # Group boxes for specific data
        self.student_group_box = self._create_specific_group_box("Student Specific Data")
        self.faculty_group_box = self._create_specific_group_box("Faculty Specific Data")
        self.staff_group_box = self._create_specific_group_box("Staff Specific Data")

    def _create_specific_group_box(self, title):
        group_box = QGroupBox(title)
        group_box.setCheckable(False)
        group_box.setVisible(False) # Hidden by default
        return group_box

    def _create_layout(self):
        main_layout = QVBoxLayout(self)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)

        # Common Data Form
        common_form_layout = QFormLayout()
        common_form_layout.addRow("Identity Type:", self.type_combo)
        common_form_layout.addRow("First Name:", self.first_name_input)
        common_form_layout.addRow("Last Name:", self.last_name_input)
        common_form_layout.addRow("Date of Birth:", self.dob_input)
        common_form_layout.addRow("Place of Birth:", self.pob_input)
        common_form_layout.addRow("Nationality:", self.nationality_input)
        common_form_layout.addRow("Gender:", self.gender_combo)
        common_form_layout.addRow("Personal Email:", self.email_input)
        common_form_layout.addRow("Phone Number:", self.phone_input)

        common_group_box = QGroupBox("Common Identity Data")
        common_group_box.setLayout(common_form_layout)
        scroll_layout.addWidget(common_group_box)

        # Student Specific Form
        student_form_layout = QFormLayout(self.student_group_box)
        student_form_layout.addRow("National ID Number:", self.stu_national_id_input)
        student_form_layout.addRow("High School Diploma:", self.stu_diploma_input)
        student_form_layout.addRow("Chosen Major/Program:", self.stu_major_input)
        student_form_layout.addRow("Entry Year:", self.stu_entry_year_input)
        student_form_layout.addRow("Academic Status:", self.stu_status_combo)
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
        button_layout.addWidget(self.submit_button)
        button_layout.addWidget(self.cancel_button)
        button_layout.addStretch()
        main_layout.addLayout(button_layout)

    def _connect_signals(self):
        self.type_combo.currentIndexChanged.connect(self._show_appropriate_specific_fields)
        self.submit_button.clicked.connect(self._create_identity)
        self.cancel_button.clicked.connect(self.reject)
        
        # --- NEW DEMAND --- Real-time validation signals
        self.first_name_input.textChanged.connect(self._validate_realtime)
        self.last_name_input.textChanged.connect(self._validate_realtime)
        self.email_input.textChanged.connect(self._validate_realtime)
        self.phone_input.textChanged.connect(self._validate_realtime)

        # Initial display based on default combo box selection
        self._show_appropriate_specific_fields(self.type_combo.currentIndex())
        self._validate_realtime() # Initial validation state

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

    def _show_appropriate_specific_fields(self, index):
        selected_type = self.type_combo.currentText()
        self.student_group_box.setVisible(False)
        self.faculty_group_box.setVisible(False)
        self.staff_group_box.setVisible(False)

        if selected_type in ["Student", "PhD Student"]:
            self.student_group_box.setVisible(True)
        elif selected_type == "Faculty":
            self.faculty_group_box.setVisible(True)
        elif selected_type in ["Staff", "Temporary", "IT Admin"]:
            self.staff_group_box.setVisible(True)

    def _get_common_data(self):
        return {
            'first_name': self.first_name_input.text().strip(),
            'last_name': self.last_name_input.text().strip(),
            'date_of_birth': self.dob_input.date().toString("yyyy-MM-dd"),
            'place_of_birth': self.pob_input.text().strip() or None,
            'nationality': self.nationality_input.text().strip() or None,
            'gender': self.gender_combo.currentText() or None,
            'personal_email': self.email_input.text().strip(),
            'phone_number': self.phone_input.text().strip() or None,
            'type': self.type_combo.currentText()
        }

    def _get_specific_data(self):
        selected_type = self.type_combo.currentText()
        specific_data = {}

        if selected_type in ["Student", "PhD Student"]:
            specific_data = {
                'national_id_number': self.stu_national_id_input.text().strip() or None,
                'high_school_diploma': self.stu_diploma_input.text().strip() or None,
                'chosen_major_program': self.stu_major_input.text().strip() or None,
                'entry_year': int(self.stu_entry_year_input.text().strip()) if self.stu_entry_year_input.text().strip().isdigit() else None,
                'academic_status': self.stu_status_combo.currentText() or None,
                'faculty_and_department': self.stu_faculty_dept_input.text().strip() or None,
                'student_group': self.stu_group_input.text().strip() or None,
                'scholarship_status': self.stu_scholarship_combo.currentText() or None,
            }
        elif selected_type == "Faculty":
            specific_data = {
                'rank': self.fac_rank_input.text().strip() or None,
                'employment_category': self.fac_employment_category_input.text().strip() or None,
                'appointment_start_date': self.fac_appointment_start_date_input.date().toString("yyyy-MM-dd") or None,
                'primary_department': self.fac_primary_dept_input.text().strip() or None,
                'secondary_departments': self.fac_secondary_depts_input.text().strip() or None,
                'office': self.fac_office_input.text().strip() or None,
                'phd_institution': self.fac_phd_institution_input.text().strip() or None,
                'research_areas': self.fac_research_areas_input.text().strip() or None,
                'habilitation_to_supervise_research': self.fac_habilitation_combo.currentText() or None,
                'contract_type': self.fac_contract_type_input.text().strip() or None,
                'contract_start_date': self.fac_contract_start_date_input.date().toString("yyyy-MM-dd") or None,
                'contract_end_date': self.fac_contract_end_date_input.date().toString("yyyy-MM-dd") or None,
                'teaching_hours': int(self.fac_teaching_hours_input.text().strip()) if self.fac_teaching_hours_input.text().strip().isdigit() else None,
            }
        elif selected_type in ["Staff", "Temporary", "IT Admin"]:
            specific_data = {
                'assigned_department_service': self.staff_assigned_dept_input.text().strip() or None,
                'job_title': self.staff_job_title_input.text().strip() or None,
                'grade': self.staff_grade_input.text().strip() or None,
                'date_of_entry_to_university': self.staff_entry_date_input.date().toString("yyyy-MM-dd") or None,
            }
        return specific_data


    def _create_identity(self):
        identity_type = self.type_combo.currentText()
        common_data = self._get_common_data()
        specific_data = self._get_specific_data()

        new_id, errors = self.controller.create_new_identity(identity_type, common_data, specific_data)

        if not errors:
            QMessageBox.information(self, "Success", f"Identity created with ID: {new_id}")
            self.accept() # Close dialog with Accepted status
        else:
            QMessageBox.critical(self, "Validation Error", "\n".join(errors))

    def _populate_prefill_data(self):
        self.first_name_input.setText(self.prefill_data.get('first_name', ''))
        self.last_name_input.setText(self.prefill_data.get('last_name', ''))
        
        dob_str = self.prefill_data.get('date_of_birth')
        if dob_str:
            self.dob_input.setDate(QDate.fromString(dob_str, "yyyy-MM-dd"))
            
        self.pob_input.setText(self.prefill_data.get('place_of_birth', ''))
        self.nationality_input.setText(self.prefill_data.get('nationality', ''))

        gender = self.prefill_data.get('gender', '')
        index = self.gender_combo.findText(gender)
        if index >= 0:
            self.gender_combo.setCurrentIndex(index)

        self.phone_input.setText(self.prefill_data.get('phone_number', ''))

        # Because the DB requires a UNIQUE email for every account row, 
        # we clear the old email and prompt for a new one
        self.email_input.setText("")
        self.email_input.setPlaceholderText("Enter a DIFFERENT unique email for this new role")

        # Remove their current role from the dropdown so they are forced to pick a new one
        original_type = self.prefill_data.get('type')
        index = self.type_combo.findText(original_type)
        if index >= 0:
            self.type_combo.removeItem(index)