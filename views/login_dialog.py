# --- NEW DEMAND --- views/login_dialog.py
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QMessageBox, QCheckBox)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor, QPalette

from controllers.auth_controller import AuthController
from config import PRIMARY_COLOR, PRIMARY_DARK_COLOR, BACKGROUND_COLOR, SURFACE_COLOR, TEXT_COLOR, ERROR_COLOR

class LoginDialog(QDialog):
    def __init__(self, auth_controller, parent=None):
        super().__init__(parent)
        self.auth_controller = auth_controller
        self.session_data = None
        self.setWindowTitle("University IAM - Login")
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
        palette.setColor(QPalette.Button, QColor(PRIMARY_COLOR))
        palette.setColor(QPalette.ButtonText, QColor(TEXT_COLOR))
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
            QPushButton#linkButton {{
                background-color: transparent; color: {PRIMARY_COLOR};
                border: none; text-align: left; text-decoration: underline;
            }}
            QPushButton#linkButton:hover {{ color: {PRIMARY_DARK_COLOR}; }}
            QCheckBox {{ color: {TEXT_COLOR}; }}
        """)

    def _create_widgets(self):
        self.title_label = QLabel("Sign In")
        self.title_label.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {PRIMARY_COLOR}; margin-bottom: 20px;")
        self.title_label.setAlignment(Qt.AlignCenter)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("ID or Email")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)

        self.show_password_cb = QCheckBox("Show Password")
        self.remember_me_cb = QCheckBox("Remember me")
        
        self.login_button = QPushButton("Login")
        self.login_button.setObjectName("primaryButton")
        
        self.forgot_pwd_button = QPushButton("Forgot password?")
        self.forgot_pwd_button.setObjectName("linkButton")

    def _create_layout(self):
        layout = QVBoxLayout(self)
        layout.addWidget(self.title_label)
        
        layout.addWidget(QLabel("Username or Email:"))
        layout.addWidget(self.username_input)
        
        layout.addWidget(QLabel("Password:"))
        layout.addWidget(self.password_input)
        
        opt_layout = QHBoxLayout()
        opt_layout.addWidget(self.show_password_cb)
        opt_layout.addStretch()
        opt_layout.addWidget(self.remember_me_cb)
        layout.addLayout(opt_layout)
        
        layout.addSpacing(10)
        layout.addWidget(self.login_button)
        layout.addWidget(self.forgot_pwd_button)
        layout.addStretch()

    def _connect_signals(self):
        self.login_button.clicked.connect(self._handle_login)
        self.show_password_cb.stateChanged.connect(self._toggle_password_visibility)
        self.forgot_pwd_button.clicked.connect(self._handle_forgot_password)

    def _toggle_password_visibility(self, state):
        if state == Qt.Checked.value:
            self.password_input.setEchoMode(QLineEdit.Normal)
        else:
            self.password_input.setEchoMode(QLineEdit.Password)

    def _handle_login(self):
        identifier = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not identifier or not password:
            QMessageBox.warning(self, "Error", "Please enter both identifier and password.")
            return

        success, status, data = self.auth_controller.login(identifier, password, "127.0.0.1")
        
        if success:
            self.session_data = data
            self.session_data['status'] = status # Pass status to main app
            self.accept()
        else:
            QMessageBox.critical(self, "Login Failed", status)

    def _handle_forgot_password(self):
        QMessageBox.information(self, "Reset Password", "A password reset link has been sent to your registered email.")
