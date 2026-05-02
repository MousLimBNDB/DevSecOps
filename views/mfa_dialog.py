# --- NEW DEMAND --- views/mfa_dialog.py
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QMessageBox, QComboBox)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette

from config import PRIMARY_COLOR, PRIMARY_DARK_COLOR, BACKGROUND_COLOR, SURFACE_COLOR, TEXT_COLOR

class MFADialog(QDialog):
    def __init__(self, auth_controller, identity_id, auth_level, parent=None):
        super().__init__(parent)
        self.auth_controller = auth_controller
        self.identity_id = identity_id
        self.auth_level = auth_level
        self.session_data = None
        self.setWindowTitle("Multi-Factor Authentication")
        self.setFixedSize(400, 250)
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
            QLineEdit, QComboBox {{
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
        self.info_label = QLabel(f"Authentication Level: {self.auth_level}\nPlease select an MFA method to verify your identity.")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setWordWrap(True) # Ensure longer messages wrap properly
        
        self.method_combo = QComboBox()
        methods = self.auth_controller.model.get_mfa_methods(self.identity_id)
        
        method_types = [m['method_type'] for m in methods] if methods else []
        
        # Always provide the option to send a confirmation code via email
        if "Email" not in method_types:
            method_types.append("Email")
            
        if not methods:
            # Mock if no methods setup yet
            for m in ["TOTP", "SMS", "Question"]:
                if m not in method_types:
                    method_types.append(m)
                    
        self.method_combo.addItems(method_types)
            
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("Enter verification code or answer")
        
        self.verify_button = QPushButton("Verify")
        self.verify_button.setObjectName("primaryButton")

    def _create_layout(self):
        layout = QVBoxLayout(self)
        layout.addWidget(self.info_label)
        layout.addSpacing(10)
        
        form_layout = QHBoxLayout()
        form_layout.addWidget(QLabel("Method:"))
        form_layout.addWidget(self.method_combo)
        layout.addLayout(form_layout)
        
        layout.addWidget(self.code_input)
        layout.addSpacing(15)
        layout.addWidget(self.verify_button)
        layout.addStretch()

    def _connect_signals(self):
        self.verify_button.clicked.connect(self._handle_verify)
        self.method_combo.currentTextChanged.connect(self._on_method_changed)
        
        # Trigger it for the first item
        self._on_method_changed(self.method_combo.currentText())

    def _on_method_changed(self, method_type):
        msg = self.auth_controller.request_mfa_challenge(self.identity_id, method_type)
        self.info_label.setText(f"Authentication Level: {self.auth_level}\n\n{msg}")

    def _handle_verify(self):
        mfa_type = self.method_combo.currentText()
        code = self.code_input.text()
        
        if not code:
            QMessageBox.warning(self, "Error", "Please enter your code or answer.")
            return
            
        success, response = self.auth_controller.verify_mfa_and_login(self.identity_id, mfa_type, code, "127.0.0.1")
        if success:
            self.session_data = response
            self.accept()
        else:
            QMessageBox.critical(self, "Verification Failed", response)
