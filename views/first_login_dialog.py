# --- NEW DEMAND --- views/first_login_dialog.py
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QMessageBox)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette

from config import PRIMARY_COLOR, PRIMARY_DARK_COLOR, BACKGROUND_COLOR, SURFACE_COLOR, TEXT_COLOR

class FirstLoginDialog(QDialog):
    def __init__(self, auth_controller, identity_id, parent=None):
        super().__init__(parent)
        self.auth_controller = auth_controller
        self.identity_id = identity_id
        self.setWindowTitle("First Login - Change Password")
        self.setFixedSize(400, 300)
        self._apply_material_theme()
        self._create_widgets()
        self._create_layout()
        self._connect_signals()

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
            QLineEdit {{
                border: 1px solid #616161; border-radius: 4px;
                padding: 8px; background-color: {SURFACE_COLOR}; color: {TEXT_COLOR};
            }}
            QPushButton#primaryButton {{
                background-color: {PRIMARY_COLOR}; color: {TEXT_COLOR};
                border: none; padding: 10px 20px; border-radius: 5px; font-weight: bold;
            }}
            QPushButton#primaryButton:hover {{ background-color: {PRIMARY_DARK_COLOR}; }}
        """)

    def _create_widgets(self):
        self.info_label = QLabel("Welcome! Since this is your first login,\nyou must change your temporary password.")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet("margin-bottom: 15px;")
        
        self.new_pwd_input = QLineEdit()
        self.new_pwd_input.setPlaceholderText("New Password")
        self.new_pwd_input.setEchoMode(QLineEdit.Password)
        
        self.confirm_pwd_input = QLineEdit()
        self.confirm_pwd_input.setPlaceholderText("Confirm New Password")
        self.confirm_pwd_input.setEchoMode(QLineEdit.Password)
        
        self.submit_button = QPushButton("Change Password")
        self.submit_button.setObjectName("primaryButton")

    def _create_layout(self):
        layout = QVBoxLayout(self)
        layout.addWidget(self.info_label)
        layout.addWidget(QLabel("New Password:"))
        layout.addWidget(self.new_pwd_input)
        layout.addWidget(QLabel("Confirm Password:"))
        layout.addWidget(self.confirm_pwd_input)
        layout.addSpacing(20)
        layout.addWidget(self.submit_button)
        layout.addStretch()

    def _connect_signals(self):
        self.submit_button.clicked.connect(self._handle_submit)

    def _handle_submit(self):
        pwd = self.new_pwd_input.text()
        confirm = self.confirm_pwd_input.text()
        
        if pwd != confirm:
            QMessageBox.warning(self, "Error", "Passwords do not match.")
            return
            
        success, errors = self.auth_controller.change_password(self.identity_id, pwd)
        if success:
            QMessageBox.information(self, "Success", "Password updated successfully. Please login again.")
            self.accept()
        else:
            QMessageBox.critical(self, "Validation Error", "\n".join(errors))
