# views/main_window.py
from PySide6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton,
                               QHBoxLayout, QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
                               QHeaderView, QSizePolicy, QDialog, QMessageBox, QComboBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPalette, QColor

from views.create_identity_dialog import CreateIdentityDialog
from views.view_identity_dialog import ViewIdentityDialog
from views.update_identity_dialog import UpdateIdentityDialog
from views.security_dashboard import SecurityDashboard
from views.admin_dashboard import AdminDashboard
from controllers.identity_controller import IdentityController
from config import PRIMARY_COLOR, PRIMARY_DARK_COLOR, ACCENT_COLOR, BACKGROUND_COLOR, SURFACE_COLOR, TEXT_COLOR, LIGHT_TEXT_COLOR, ERROR_COLOR, ID_PREFIXES, STATUS_TRANSITIONS

class MainWindow(QMainWindow):
    def __init__(self, controller, current_user_id):
        super().__init__()
        self.controller = controller
        self.current_user_id = current_user_id
        
        # --- NEW DEMAND --- Fetch current user info for RBAC
        self.current_user, _ = self.controller.get_identity_details(self.current_user_id)
        creds = self.controller.auth_controller.model.get_auth_credentials(self.current_user_id)
        self.auth_level = creds['auth_level'] if creds else 'L1'

        self.setWindowTitle("University IAM System")
        self.setGeometry(100, 100, 1200, 800)

        self._apply_material_theme()
        self._create_widgets()
        self._create_layout()
        self._connect_signals()
        self.load_identities_to_table()

    def _apply_material_theme(self):
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(BACKGROUND_COLOR))
        palette.setColor(QPalette.WindowText, QColor(TEXT_COLOR))
        palette.setColor(QPalette.Base, QColor(SURFACE_COLOR)) # Input fields, table cells
        palette.setColor(QPalette.AlternateBase, QColor(BACKGROUND_COLOR)) # Alternate row color in tables
        palette.setColor(QPalette.ToolTipBase, QColor(TEXT_COLOR))
        palette.setColor(QPalette.ToolTipText, QColor(TEXT_COLOR))
        palette.setColor(QPalette.Text, QColor(TEXT_COLOR))
        palette.setColor(QPalette.Button, QColor(PRIMARY_COLOR))
        palette.setColor(QPalette.ButtonText, QColor(TEXT_COLOR)) # Buttons text is white
        palette.setColor(QPalette.BrightText, QColor("red"))
        palette.setColor(QPalette.Link, QColor(PRIMARY_DARK_COLOR))
        palette.setColor(QPalette.Highlight, QColor(ACCENT_COLOR))
        palette.setColor(QPalette.HighlightedText, QColor(TEXT_COLOR))
        self.setPalette(palette)

        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {BACKGROUND_COLOR};
            }}
            QPushButton {{
                background-color: {PRIMARY_COLOR};
                color: {TEXT_COLOR}; /* Use TEXT_COLOR for contrast */
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {PRIMARY_DARK_COLOR};
            }}
            QLineEdit, QComboBox {{
                border: 1px solid #616161; /* Darker border for dark mode */
                border-radius: 4px;
                padding: 5px;
                background-color: {SURFACE_COLOR}; /* Use SURFACE_COLOR for input fields */
                color: {TEXT_COLOR};
            }}
            QTableWidget {{
                border: 1px solid #555555; /* Darker border for tables */
                border-radius: 5px;
                background-color: {SURFACE_COLOR}; /* Use SURFACE_COLOR for table background */
                gridline-color: #616161; /* Darker grid lines */
                color: {TEXT_COLOR};
            }}
            QHeaderView::section {{
                background-color: {PRIMARY_DARK_COLOR}; /* Darker primary for header */
                color: {TEXT_COLOR};
                padding: 5px;
                border: 1px solid #424242; /* Slightly darker border for header */
                font-weight: bold;
            }}
            QLabel#headerLabel {{
                font-size: 24px;
                font-weight: bold;
                color: {PRIMARY_COLOR}; /* Use PRIMARY_COLOR for header text */
                margin-bottom: 15px;
            }}
            QLabel {{ /* General QLabel styling */
                color: {TEXT_COLOR};
            }}
        """)

    def _create_widgets(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        user_name = f"{self.current_user.get('first_name', '')} {self.current_user.get('last_name', '')}"
        role_display = self.current_user.get('type', 'User')
        self.header_label = QLabel(f"University Identity Management System\nLogged in as: {user_name} - {role_display} ({self.auth_level})")
        self.header_label.setObjectName("headerLabel") # For specific styling
        self.header_label.setAlignment(Qt.AlignCenter)

        self.create_button = QPushButton("Create New Identity")
        self.view_button = QPushButton("View Identity")
        self.update_button = QPushButton("Update Identity")
        self.add_role_button = QPushButton("Add New Role")
        self.deactivate_button = QPushButton("Deactivate Identity")
        self.refresh_button = QPushButton("Refresh List")
        
        # --- NEW DEMAND --- RBAC: Hide modification buttons for non-admins
        if self.auth_level not in ['L3', 'L4']:
            self.create_button.setVisible(False)
            self.update_button.setVisible(False)
            self.add_role_button.setVisible(False)
            self.deactivate_button.setVisible(False)
        
        # --- NEW DEMAND --- Dashboard Buttons
        self.security_dash_button = QPushButton("User Security" if self.auth_level in ['L3', 'L4'] else "My Security")
        self.admin_dash_button = QPushButton("Admin Auth Dashboard")
        self.logout_button = QPushButton("Logout")
        self.logout_button.setStyleSheet(f"background-color: {ERROR_COLOR};")

        # --- NEW DEMAND --- RBAC: Hide Admin Dashboard for non-L4
        if self.auth_level != 'L4':
            self.admin_dash_button.setVisible(False)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by ID, Name, or Email...")
        
        # --- NEW DEMAND --- Advanced Search Filters UI
        self.filter_type_combo = QComboBox()
        self.filter_type_combo.addItem("All Types")
        self.filter_type_combo.addItems(list(ID_PREFIXES.keys()))
        
        self.filter_status_combo = QComboBox()
        self.filter_status_combo.addItem("All Statuses")
        self.filter_status_combo.addItems(list(STATUS_TRANSITIONS.keys()))
        
        self.filter_year_input = QLineEdit()
        self.filter_year_input.setPlaceholderText("Year (e.g. 2024)")
        self.filter_year_input.setMaximumWidth(100)

        self.search_button = QPushButton("Search")

        self.identity_table = QTableWidget()
        self.identity_table.setColumnCount(7)
        self.identity_table.setHorizontalHeaderLabels(["ID", "Type", "First Name", "Last Name", "Email", "Status", "Creation Date"])
        self.identity_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.identity_table.setSelectionBehavior(QTableWidget.SelectRows) # Select entire rows
        self.identity_table.setEditTriggers(QTableWidget.NoEditTriggers) # Make table read-only

    def _create_layout(self):
        main_layout = QVBoxLayout(self.central_widget)
        main_layout.setAlignment(Qt.AlignTop)
        main_layout.addWidget(self.header_label, alignment=Qt.AlignCenter)

        # Button Layout
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.create_button)
        button_layout.addWidget(self.view_button)
        button_layout.addWidget(self.update_button)
        button_layout.addWidget(self.add_role_button)
        button_layout.addWidget(self.deactivate_button)
        button_layout.addWidget(self.refresh_button)
        
        # --- NEW DEMAND --- Dashboard Buttons
        button_layout.addWidget(self.security_dash_button)
        button_layout.addWidget(self.admin_dash_button)
        button_layout.addWidget(self.logout_button)
        
        main_layout.addLayout(button_layout)

        # Search Layout
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("Search:"))
        search_layout.addWidget(self.search_input)
        # --- NEW DEMAND --- Adding filters to layout
        search_layout.addWidget(QLabel("Type:"))
        search_layout.addWidget(self.filter_type_combo)
        search_layout.addWidget(QLabel("Status:"))
        search_layout.addWidget(self.filter_status_combo)
        search_layout.addWidget(QLabel("Year:"))
        search_layout.addWidget(self.filter_year_input)
        search_layout.addWidget(self.search_button)
        main_layout.addLayout(search_layout)

        main_layout.addWidget(self.identity_table)

    def _connect_signals(self):
        self.create_button.clicked.connect(self._open_create_identity_dialog)
        self.view_button.clicked.connect(self._open_view_identity_dialog)
        self.update_button.clicked.connect(self._open_update_identity_dialog)
        self.add_role_button.clicked.connect(self._open_add_role_dialog)
        self.deactivate_button.clicked.connect(self._deactivate_selected_identity)
        self.refresh_button.clicked.connect(lambda: self.load_identities_to_table())
        self.search_button.clicked.connect(self._perform_search)
        self.search_input.returnPressed.connect(self._perform_search) # Search on Enter key
        
        # --- NEW DEMAND --- Dashboard Buttons
        self.security_dash_button.clicked.connect(self._open_security_dashboard)
        self.admin_dash_button.clicked.connect(self._open_admin_dashboard)
        self.logout_button.clicked.connect(self._handle_logout)

    def load_identities_to_table(self, identities=None):
        if identities is None:
            identities = self.controller.get_all_identities()

        self.identity_table.setRowCount(0) # Clear existing rows
        for row_idx, identity in enumerate(identities):
            self.identity_table.insertRow(row_idx)
            self.identity_table.setItem(row_idx, 0, QTableWidgetItem(identity.get('id', '')))
            self.identity_table.setItem(row_idx, 1, QTableWidgetItem(identity.get('type', '')))
            self.identity_table.setItem(row_idx, 2, QTableWidgetItem(identity.get('first_name', '')))
            self.identity_table.setItem(row_idx, 3, QTableWidgetItem(identity.get('last_name', '')))
            self.identity_table.setItem(row_idx, 4, QTableWidgetItem(identity.get('personal_email', '')))
            self.identity_table.setItem(row_idx, 5, QTableWidgetItem(identity.get('status', '')))
            self.identity_table.setItem(row_idx, 6, QTableWidgetItem(identity.get('creation_date', '')))

    def _get_selected_identity_id(self):
        selected_rows = self.identity_table.selectedItems()
        if selected_rows:
            # Get the ID from the first column of the selected row
            return selected_rows[0].data(Qt.DisplayRole)
        QMessageBox.warning(self, "Selection Error", "Please select an identity from the table.")
        return None

    def _open_create_identity_dialog(self):
        dialog = CreateIdentityDialog(self.controller, self)
        if dialog.exec() == QDialog.Accepted:
            QMessageBox.information(self, "Success", "Identity created successfully!")
            self.load_identities_to_table()

    def _open_view_identity_dialog(self):
        identity_id = self._get_selected_identity_id()
        if identity_id:
            identity, specific_data = self.controller.get_identity_details(identity_id)
            if identity:
                dialog = ViewIdentityDialog(identity, specific_data, self)
                dialog.exec()
            else:
                QMessageBox.warning(self, "Error", f"Could not find identity with ID: {identity_id}")

    def _open_update_identity_dialog(self):
        identity_id = self._get_selected_identity_id()
        if identity_id:
            # Protect Root Admin
            if identity_id == "ADM202600001" and self.current_user_id != "ADM202600001":
                QMessageBox.warning(self, "Permission Denied", "You do not have permission to modify the Root Administrator.")
                return

            identity, specific_data = self.controller.get_identity_details(identity_id)
            if identity:
                dialog = UpdateIdentityDialog(self.controller, identity, specific_data, self)
                if dialog.exec() == QDialog.Accepted:
                    QMessageBox.information(self, "Success", f"Identity {identity_id} updated successfully!")
                    self.load_identities_to_table()
            else:
                QMessageBox.warning(self, "Error", f"Could not find identity with ID: {identity_id}")

    def _deactivate_selected_identity(self):
        identity_id = self._get_selected_identity_id()
        if identity_id:
            # Protect Root Admin
            if identity_id == "ADM202600001" and self.current_user_id != "ADM202600001":
                QMessageBox.warning(self, "Permission Denied", "You do not have permission to deactivate the Root Administrator.")
                return

            reply = QMessageBox.question(self, "Deactivate Identity",
                                         f"Are you sure you want to deactivate identity {identity_id}?",
                                         QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                errors = self.controller.deactivate_identity(identity_id)
                if not errors:
                    QMessageBox.information(self, "Success", f"Identity {identity_id} deactivated.")
                    self.load_identities_to_table()
                else:
                    QMessageBox.critical(self, "Error", "\n".join(errors))

    def _perform_search(self):
        query = self.search_input.text().strip()
        
        # --- NEW DEMAND --- Construct filters
        filters = {}
        if self.filter_type_combo.currentText() != "All Types":
            filters['type'] = self.filter_type_combo.currentText()
        if self.filter_status_combo.currentText() != "All Statuses":
            filters['status'] = self.filter_status_combo.currentText()
        year_text = self.filter_year_input.text().strip()
        if year_text and year_text.isdigit():
            filters['year'] = year_text

        # Call search even if query is empty to apply filters
        results = self.controller.search_identities(query, filters)
        self.load_identities_to_table(results)
        if not results and (query or filters):
            QMessageBox.information(self, "Search Results", "No identities found matching the search criteria.")
    
    def _open_add_role_dialog(self):
        identity_id = self._get_selected_identity_id()
        if identity_id:
            # Protect Root Admin
            if identity_id == "ADM202600001" and self.current_user_id != "ADM202600001":
                QMessageBox.warning(self, "Permission Denied", "You do not have permission to add roles to the Root Administrator.")
                return

            identity, _ = self.controller.get_identity_details(identity_id)
            if identity:
                # Open the create dialog, but pass the existing identity as prefill_data
                dialog = CreateIdentityDialog(self.controller, self, prefill_data=identity)
                if dialog.exec() == QDialog.Accepted:
                    QMessageBox.information(self, "Success", "New role identity created successfully!")
                    self.load_identities_to_table()
            else:
                QMessageBox.warning(self, "Error", f"Could not find identity with ID: {identity_id}")

    # --- NEW DEMAND --- Open Dashboards
    def _open_security_dashboard(self):
        if self.auth_level in ['L3', 'L4']:
            identity_id = self._get_selected_identity_id()
        else:
            identity_id = self.current_user_id # L1/L2 can only view their own
            
        if identity_id:
            dialog = SecurityDashboard(self.controller.auth_controller, identity_id, self)
            dialog.exec()

    def _open_admin_dashboard(self):
        dialog = AdminDashboard(self.controller.auth_controller, self)
        dialog.exec()

    def _handle_logout(self):
        reply = QMessageBox.question(self, "Logout", "Are you sure you want to log out?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.logout_requested = True
            self.close()