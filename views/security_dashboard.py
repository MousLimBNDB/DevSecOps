# --- NEW DEMAND --- views/security_dashboard.py
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
                               QTableWidgetItem, QHeaderView, QPushButton)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette

from config import PRIMARY_COLOR, PRIMARY_DARK_COLOR, BACKGROUND_COLOR, SURFACE_COLOR, TEXT_COLOR

class SecurityDashboard(QDialog):
    def __init__(self, auth_controller, identity_id, parent=None):
        super().__init__(parent)
        self.auth_controller = auth_controller
        self.identity_id = identity_id
        self.setWindowTitle("My Security Dashboard")
        self.setMinimumSize(600, 400)
        self._apply_material_theme()
        self._create_widgets()
        self._create_layout()
        self._populate_data()

    def _apply_material_theme(self):
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(BACKGROUND_COLOR))
        palette.setColor(QPalette.WindowText, QColor(TEXT_COLOR))
        palette.setColor(QPalette.Base, QColor(SURFACE_COLOR))
        palette.setColor(QPalette.Text, QColor(TEXT_COLOR))
        self.setPalette(palette)
        
        self.setStyleSheet(f"""
            QDialog {{ background-color: {BACKGROUND_COLOR}; }}
            QLabel {{ color: {TEXT_COLOR}; font-size: 14px; }}
            QTableWidget {{
                border: 1px solid #555555; border-radius: 5px;
                background-color: {SURFACE_COLOR}; gridline-color: #616161; color: {TEXT_COLOR};
            }}
            QHeaderView::section {{
                background-color: {PRIMARY_DARK_COLOR}; color: {TEXT_COLOR}; padding: 5px; font-weight: bold;
            }}
            QPushButton#primaryButton {{
                background-color: {PRIMARY_COLOR}; color: {TEXT_COLOR};
                border: none; padding: 10px 20px; border-radius: 5px; font-weight: bold;
            }}
        """)

    def _create_widgets(self):
        self.level_label = QLabel("Current Authentication Level: Loading...")
        self.pwd_age_label = QLabel("Last Password Change: Loading...")
        
        self.mfa_status_label = QLabel("2FA Status: Loading...")
        self.mfa_toggle_btn = QPushButton("Toggle 2FA")
        self.mfa_toggle_btn.setObjectName("primaryButton")
        self.mfa_toggle_btn.clicked.connect(self._toggle_mfa)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Timestamp", "Event", "Status", "IP Address"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)

        self.close_button = QPushButton("Close")
        self.close_button.setObjectName("primaryButton")
        self.close_button.clicked.connect(self.accept)

    def _create_layout(self):
        layout = QVBoxLayout(self)
        layout.addWidget(self.level_label)
        layout.addWidget(self.pwd_age_label)
        
        mfa_layout = QHBoxLayout()
        mfa_layout.addWidget(self.mfa_status_label)
        mfa_layout.addSpacing(10)
        mfa_layout.addWidget(self.mfa_toggle_btn)
        mfa_layout.addStretch()
        layout.addLayout(mfa_layout)
        
        layout.addSpacing(10)
        layout.addWidget(QLabel("Recent Authentication Activity:"))
        layout.addWidget(self.history_table)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(self.close_button)
        layout.addLayout(btn_layout)

    def _populate_data(self):
        creds = self.auth_controller.model.get_auth_credentials(self.identity_id)
        if creds:
            self.auth_level = creds['auth_level']
            self.level_label.setText(f"Current Authentication Level: {self.auth_level}")
            last_change = creds['last_password_change']
            self.pwd_age_label.setText(f"Last Password Change: {last_change if last_change else 'Never'}")
            
            # Ensure the mfa column is generated and fetch it
            try:
                self.mfa_enabled = creds.get('mfa_enabled', 0)
            except KeyError:
                self.mfa_enabled = 0
            
            self._update_mfa_ui()
            
    def _update_mfa_ui(self):
        if self.auth_level in ['L2', 'L3', 'L4']:
            self.mfa_status_label.setText("2FA Status: Enabled (Mandatory for your security level)")
            self.mfa_toggle_btn.setEnabled(False)
            self.mfa_toggle_btn.setStyleSheet("background-color: #555555; color: #888888;")
        else:
            status = "Enabled" if self.mfa_enabled else "Disabled"
            self.mfa_status_label.setText(f"2FA Status: {status} (Optional for L1 accounts)")
            self.mfa_toggle_btn.setText("Disable 2FA" if self.mfa_enabled else "Enable 2FA")
            
    def _toggle_mfa(self):
        new_state = 0 if self.mfa_enabled else 1
        success = self.auth_controller.model.set_mfa_enabled(self.identity_id, new_state)
        if success:
            self.mfa_enabled = new_state
            self._update_mfa_ui()
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self, "Success", f"2FA has been {'enabled' if new_state else 'disabled'} successfully.")
        else:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Error", "Failed to update 2FA settings.")
            
        conn = self.auth_controller.model._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT timestamp, event_type, success, ip_address 
            FROM auth_audit_log 
            WHERE identity_id = ? 
            ORDER BY timestamp DESC LIMIT 20
        ''', (self.identity_id,))
        logs = cursor.fetchall()
        conn.close()
        
        self.history_table.setRowCount(0)
        for row_idx, log in enumerate(logs):
            self.history_table.insertRow(row_idx)
            self.history_table.setItem(row_idx, 0, QTableWidgetItem(log[0]))
            self.history_table.setItem(row_idx, 1, QTableWidgetItem(log[1]))
            self.history_table.setItem(row_idx, 2, QTableWidgetItem("Success" if log[2] else "Failed"))
            self.history_table.setItem(row_idx, 3, QTableWidgetItem(str(log[3])))
