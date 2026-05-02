# views/view_identity_dialog.py
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QFormLayout, QGroupBox, QScrollArea, QWidget)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont, QColor, QPalette

from config import PRIMARY_COLOR, PRIMARY_DARK_COLOR, BACKGROUND_COLOR, SURFACE_COLOR, TEXT_COLOR
#                                                                           ^^^^^^^^^^^^^^  Add this
class ViewIdentityDialog(QDialog):
    def __init__(self, identity_data, specific_data, parent=None):
        super().__init__(parent)
        self.identity_data = identity_data
        self.specific_data = specific_data
        self.setWindowTitle(f"View Identity: {identity_data.get('id')}")
        self.setMinimumSize(500, 600)

        self._apply_material_theme()
        self._create_widgets()
        self._create_layout()
        self._populate_data()

    def _apply_material_theme(self):
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(BACKGROUND_COLOR))
        palette.setColor(QPalette.WindowText, QColor(TEXT_COLOR))
        palette.setColor(QPalette.Base, QColor(SURFACE_COLOR)) # Read-only QLineEdits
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
            QLineEdit {{
                border: 1px solid #616161;
                border-radius: 4px;
                padding: 6px;
                background-color: {SURFACE_COLOR}; /* Use SURFACE_COLOR for input fields */
                color: {TEXT_COLOR};
                read-only: true;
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
        self.id_label.setReadOnly(True)
        self.type_label = QLineEdit()
        self.type_label.setReadOnly(True)
        self.first_name_label = QLineEdit()
        self.first_name_label.setReadOnly(True)
        self.last_name_label = QLineEdit()
        self.last_name_label.setReadOnly(True)
        self.dob_label = QLineEdit()
        self.dob_label.setReadOnly(True)
        self.pob_label = QLineEdit()
        self.pob_label.setReadOnly(True)
        self.nationality_label = QLineEdit()
        self.nationality_label.setReadOnly(True)
        self.gender_label = QLineEdit()
        self.gender_label.setReadOnly(True)
        self.email_label = QLineEdit()
        self.email_label.setReadOnly(True)
        self.phone_label = QLineEdit()
        self.phone_label.setReadOnly(True)
        self.status_label = QLineEdit()
        self.status_label.setReadOnly(True)
        self.creation_date_label = QLineEdit()
        self.creation_date_label.setReadOnly(True)

        # Specific Data fields (using QLineEdit as read-only)
        # Student
        self.stu_national_id = QLineEdit(); self.stu_national_id.setReadOnly(True)
        self.stu_diploma = QLineEdit(); self.stu_diploma.setReadOnly(True)
        self.stu_major = QLineEdit(); self.stu_major.setReadOnly(True)
        self.stu_entry_year = QLineEdit(); self.stu_entry_year.setReadOnly(True)
        self.stu_academic_status = QLineEdit(); self.stu_academic_status.setReadOnly(True)
        self.stu_faculty_dept = QLineEdit(); self.stu_faculty_dept.setReadOnly(True)
        self.stu_group = QLineEdit(); self.stu_group.setReadOnly(True)
        self.stu_scholarship = QLineEdit(); self.stu_scholarship.setReadOnly(True)

        # Faculty
        self.fac_rank = QLineEdit(); self.fac_rank.setReadOnly(True)
        self.fac_employment_category = QLineEdit(); self.fac_employment_category.setReadOnly(True)
        self.fac_appointment_start_date = QLineEdit(); self.fac_appointment_start_date.setReadOnly(True)
        self.fac_primary_dept = QLineEdit(); self.fac_primary_dept.setReadOnly(True)
        self.fac_secondary_depts = QLineEdit(); self.fac_secondary_depts.setReadOnly(True)
        self.fac_office = QLineEdit(); self.fac_office.setReadOnly(True)
        self.fac_phd_institution = QLineEdit(); self.fac_phd_institution.setReadOnly(True)
        self.fac_research_areas = QLineEdit(); self.fac_research_areas.setReadOnly(True)
        self.fac_habilitation = QLineEdit(); self.fac_habilitation.setReadOnly(True)
        self.fac_contract_type = QLineEdit(); self.fac_contract_type.setReadOnly(True)
        self.fac_contract_start_date = QLineEdit(); self.fac_contract_start_date.setReadOnly(True)
        self.fac_contract_end_date = QLineEdit(); self.fac_contract_end_date.setReadOnly(True)
        self.fac_teaching_hours = QLineEdit(); self.fac_teaching_hours.setReadOnly(True)

        # Staff
        self.staff_assigned_dept = QLineEdit(); self.staff_assigned_dept.setReadOnly(True)
        self.staff_job_title = QLineEdit(); self.staff_job_title.setReadOnly(True)
        self.staff_grade = QLineEdit(); self.staff_grade.setReadOnly(True)
        self.staff_entry_date = QLineEdit(); self.staff_entry_date.setReadOnly(True)

        self.close_button = QPushButton("Close")
        self.close_button.clicked.connect(self.accept)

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
        common_form_layout.addRow("Type:", self.type_label)
        common_form_layout.addRow("First Name:", self.first_name_label)
        common_form_layout.addRow("Last Name:", self.last_name_label)
        common_form_layout.addRow("Date of Birth:", self.dob_label)
        common_form_layout.addRow("Place of Birth:", self.pob_label)
        common_form_layout.addRow("Nationality:", self.nationality_label)
        common_form_layout.addRow("Gender:", self.gender_label)
        common_form_layout.addRow("Personal Email:", self.email_label)
        common_form_layout.addRow("Phone Number:", self.phone_label)
        common_form_layout.addRow("Status:", self.status_label)
        common_form_layout.addRow("Creation Date:", self.creation_date_label)

        common_group_box = QGroupBox("Common Identity Data")
        common_group_box.setLayout(common_form_layout)
        scroll_layout.addWidget(common_group_box)

        # Student Specific Form
        student_form_layout = QFormLayout(self.student_group_box)
        student_form_layout.addRow("National ID Number:", self.stu_national_id)
        student_form_layout.addRow("High School Diploma:", self.stu_diploma)
        student_form_layout.addRow("Chosen Major/Program:", self.stu_major)
        student_form_layout.addRow("Entry Year:", self.stu_entry_year)
        student_form_layout.addRow("Academic Status:", self.stu_academic_status)
        student_form_layout.addRow("Faculty & Department:", self.stu_faculty_dept)
        student_form_layout.addRow("Student Group:", self.stu_group)
        student_form_layout.addRow("Scholarship Status:", self.stu_scholarship)
        scroll_layout.addWidget(self.student_group_box)

        # Faculty Specific Form
        faculty_form_layout = QFormLayout(self.faculty_group_box)
        faculty_form_layout.addRow("Rank:", self.fac_rank)
        faculty_form_layout.addRow("Employment Category:", self.fac_employment_category)
        faculty_form_layout.addRow("Appointment Start Date:", self.fac_appointment_start_date)
        faculty_form_layout.addRow("Primary Department:", self.fac_primary_dept)
        faculty_form_layout.addRow("Secondary Departments:", self.fac_secondary_depts)
        faculty_form_layout.addRow("Office:", self.fac_office)
        faculty_form_layout.addRow("PhD Institution:", self.fac_phd_institution)
        faculty_form_layout.addRow("Research Areas:", self.fac_research_areas)
        faculty_form_layout.addRow("Habilitation to Supervise Research:", self.fac_habilitation)
        faculty_form_layout.addRow("Contract Type:", self.fac_contract_type)
        faculty_form_layout.addRow("Contract Start Date:", self.fac_contract_start_date)
        faculty_form_layout.addRow("Contract End Date:", self.fac_contract_end_date)
        faculty_form_layout.addRow("Teaching Hours:", self.fac_teaching_hours)
        scroll_layout.addWidget(self.faculty_group_box)

        # Staff Specific Form
        staff_form_layout = QFormLayout(self.staff_group_box)
        staff_form_layout.addRow("Assigned Department/Service:", self.staff_assigned_dept)
        staff_form_layout.addRow("Job Title:", self.staff_job_title)
        staff_form_layout.addRow("Grade:", self.staff_grade)
        staff_form_layout.addRow("Date of Entry to University:", self.staff_entry_date)
        scroll_layout.addWidget(self.staff_group_box)

        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.close_button)
        button_layout.addStretch()
        main_layout.addLayout(button_layout)

    def _populate_data(self):
        # Populate common data
        self.id_label.setText(self.identity_data.get('id', 'N/A'))
        self.type_label.setText(self.identity_data.get('type', 'N/A'))
        self.first_name_label.setText(self.identity_data.get('first_name', 'N/A'))
        self.last_name_label.setText(self.identity_data.get('last_name', 'N/A'))
        self.dob_label.setText(self.identity_data.get('date_of_birth', 'N/A'))
        self.pob_label.setText(self.identity_data.get('place_of_birth', 'N/A'))
        self.nationality_label.setText(self.identity_data.get('nationality', 'N/A'))
        self.gender_label.setText(self.identity_data.get('gender', 'N/A'))
        self.email_label.setText(self.identity_data.get('personal_email', 'N/A'))
        self.phone_label.setText(self.identity_data.get('phone_number', 'N/A'))
        self.status_label.setText(self.identity_data.get('status', 'N/A'))
        self.creation_date_label.setText(self.identity_data.get('creation_date', 'N/A'))

        # Populate specific data and show relevant group box
        identity_type = self.identity_data.get('type')
        if identity_type in ["Student", "PhD Student"]:
            self.student_group_box.setVisible(True)
            if self.specific_data:
                self.stu_national_id.setText(self.specific_data.get('national_id_number', 'N/A'))
                self.stu_diploma.setText(self.specific_data.get('high_school_diploma', 'N/A'))
                self.stu_major.setText(self.specific_data.get('chosen_major_program', 'N/A'))
                self.stu_entry_year.setText(str(self.specific_data.get('entry_year', 'N/A')))
                self.stu_academic_status.setText(self.specific_data.get('academic_status', 'N/A'))
                self.stu_faculty_dept.setText(self.specific_data.get('faculty_and_department', 'N/A'))
                self.stu_group.setText(self.specific_data.get('student_group', 'N/A'))
                self.stu_scholarship.setText(self.specific_data.get('scholarship_status', 'N/A'))
        elif identity_type == "Faculty":
            self.faculty_group_box.setVisible(True)
            if self.specific_data:
                self.fac_rank.setText(self.specific_data.get('rank', 'N/A'))
                self.fac_employment_category.setText(self.specific_data.get('employment_category', 'N/A'))
                self.fac_appointment_start_date.setText(self.specific_data.get('appointment_start_date', 'N/A'))
                self.fac_primary_dept.setText(self.specific_data.get('primary_department', 'N/A'))
                self.fac_secondary_depts.setText(self.specific_data.get('secondary_departments', 'N/A'))
                self.fac_office.setText(self.specific_data.get('office', 'N/A'))
                self.fac_phd_institution.setText(self.specific_data.get('phd_institution', 'N/A'))
                self.fac_research_areas.setText(self.specific_data.get('research_areas', 'N/A'))
                self.fac_habilitation.setText(self.specific_data.get('habilitation_to_supervise_research', 'N/A'))
                self.fac_contract_type.setText(self.specific_data.get('contract_type', 'N/A'))
                self.fac_contract_start_date.setText(self.specific_data.get('contract_start_date', 'N/A'))
                self.fac_contract_end_date.setText(self.specific_data.get('contract_end_date', 'N/A'))
                self.fac_teaching_hours.setText(str(self.specific_data.get('teaching_hours', 'N/A')))
        elif identity_type in ["Staff", "Temporary", "IT Admin"]:
            self.staff_group_box.setVisible(True)
            if self.specific_data:
                self.staff_assigned_dept.setText(self.specific_data.get('assigned_department_service', 'N/A'))
                self.staff_job_title.setText(self.specific_data.get('job_title', 'N/A'))
                self.staff_grade.setText(self.specific_data.get('grade', 'N/A'))
                self.staff_entry_date.setText(self.specific_data.get('date_of_entry_to_university', 'N/A'))