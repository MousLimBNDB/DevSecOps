# --- NEW DEMAND --- views/admin_dashboard.py
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
                               QTableWidgetItem, QHeaderView, QPushButton, QTabWidget, QWidget)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette

from config import PRIMARY_COLOR, PRIMARY_DARK_COLOR, BACKGROUND_COLOR, SURFACE_COLOR, TEXT_COLOR

class AdminDashboard(QDialog):
    def __init__(self, auth_controller, parent=None):
        super().__init__(parent)
        self.auth_controller = auth_controller
        self.setWindowTitle("Admin Security Dashboard")
        self.setMinimumSize(800, 600)
        self._apply_material_theme()
        self._create_widgets()
        self._create_layout()
        self._populate_audit_logs()
        self._populate_user_status()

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
            QTabWidget::pane {{ border: 1px solid #555555; }}
            QTabBar::tab {{ background-color: {SURFACE_COLOR}; color: {TEXT_COLOR}; padding: 8px 20px; }}
            QTabBar::tab:selected {{ background-color: {PRIMARY_DARK_COLOR}; }}
        """)

    def _create_widgets(self):
        self.tabs = QTabWidget()
        
        # Tab 1: Audit Logs
        self.audit_tab = QWidget()
        self.audit_table = QTableWidget()
        self.audit_table.setColumnCount(6)
        self.audit_table.setHorizontalHeaderLabels(["ID", "Timestamp", "User ID", "Event", "Status", "Reason"])
        self.audit_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.audit_table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        # Tab 2: User Statuses
        self.status_tab = QWidget()
        self.status_table = QTableWidget()
        self.status_table.setColumnCount(5)
        self.status_table.setHorizontalHeaderLabels(["User ID", "Auth Level", "Failed Attempts", "Locked Until", "Last Pwd Change"])
        self.status_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.status_table.setEditTriggers(QTableWidget.NoEditTriggers)

        self.close_button = QPushButton("Close")
        self.close_button.setObjectName("primaryButton")
        self.close_button.clicked.connect(self.accept)

    def _create_layout(self):
        layout = QVBoxLayout(self)
        
        audit_layout = QVBoxLayout(self.audit_tab)
        audit_layout.addWidget(self.audit_table)
        
        status_layout = QVBoxLayout(self.status_tab)
        status_layout.addWidget(self.status_table)
        
        self.tabs.addTab(self.audit_tab, "Audit Logs")
        self.tabs.addTab(self.status_tab, "User Status Overview")
        
        layout.addWidget(self.tabs)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(self.close_button)
        layout.addLayout(btn_layout)

    def _populate_audit_logs(self):
        conn = self.auth_controller.model._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, timestamp, identity_id, event_type, success, failure_reason 
            FROM auth_audit_log 
            ORDER BY timestamp DESC LIMIT 50
        ''')
        logs = cursor.fetchall()
        conn.close()
        
        self.audit_table.setRowCount(0)
        for row_idx, log in enumerate(logs):
            self.audit_table.insertRow(row_idx)
            self.audit_table.setItem(row_idx, 0, QTableWidgetItem(str(log[0])))
            self.audit_table.setItem(row_idx, 1, QTableWidgetItem(log[1]))
            self.audit_table.setItem(row_idx, 2, QTableWidgetItem(str(log[2])))
            self.audit_table.setItem(row_idx, 3, QTableWidgetItem(log[3]))
            self.audit_table.setItem(row_idx, 4, QTableWidgetItem("Success" if log[4] else "Failed"))
            self.audit_table.setItem(row_idx, 5, QTableWidgetItem(str(log[5] or '')))

    def _populate_user_status(self):
        conn = self.auth_controller.model._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT identity_id, auth_level, failed_attempts, lock_until, last_password_change
            FROM auth_credentials
        ''')
        users = cursor.fetchall()
        conn.close()
        
        self.status_table.setRowCount(0)
        for row_idx, user in enumerate(users):
            self.status_table.insertRow(row_idx)
            self.status_table.setItem(row_idx, 0, QTableWidgetItem(str(user[0])))
            self.status_table.setItem(row_idx, 1, QTableWidgetItem(str(user[1])))
            self.status_table.setItem(row_idx, 2, QTableWidgetItem(str(user[2])))
            self.status_table.setItem(row_idx, 3, QTableWidgetItem(str(user[3] or '')))
            self.status_table.setItem(row_idx, 4, QTableWidgetItem(str(user[4] or 'Never')))
