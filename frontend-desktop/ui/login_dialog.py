"""
Login Dialog for authentication.
"""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTabWidget, QWidget
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from services.api import api


class LoginDialog(QDialog):
    """Login/Register dialog."""
    
    def __init__(self, parent=None, register_mode=False):
        super().__init__(parent)
        self.user_data = None
        self.token = None
        
        self.setup_ui()
        
        if register_mode:
            self.tab_widget.setCurrentIndex(1)
    
    def setup_ui(self):
        """Set up the dialog UI."""
        self.setWindowTitle("Authentication")
        self.setMinimumWidth(400)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title = QLabel("⚗️ Chemical Equipment Visualizer")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Tab widget for Login/Register
        self.tab_widget = QTabWidget()
        
        # Login Tab
        login_widget = self.create_login_tab()
        self.tab_widget.addTab(login_widget, "Login")
        
        # Register Tab
        register_widget = self.create_register_tab()
        self.tab_widget.addTab(register_widget, "Register")
        
        layout.addWidget(self.tab_widget)
    
    def create_login_tab(self) -> QWidget:
        """Create login form."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # Username
        layout.addWidget(QLabel("Username"))
        self.login_username = QLineEdit()
        self.login_username.setPlaceholderText("Enter your username")
        layout.addWidget(self.login_username)
        
        # Password
        layout.addWidget(QLabel("Password"))
        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText("Enter your password")
        self.login_password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.login_password)
        
        layout.addSpacing(10)
        
        # Login button
        login_btn = QPushButton("Sign In")
        login_btn.setMinimumHeight(45)
        login_btn.clicked.connect(self.do_login)
        layout.addWidget(login_btn)
        
        # Enter key handling
        self.login_password.returnPressed.connect(self.do_login)
        
        layout.addStretch()
        
        return widget
    
    def create_register_tab(self) -> QWidget:
        """Create register form."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # Username
        layout.addWidget(QLabel("Username"))
        self.reg_username = QLineEdit()
        self.reg_username.setPlaceholderText("Choose a username")
        layout.addWidget(self.reg_username)
        
        # Email
        layout.addWidget(QLabel("Email"))
        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText("Enter your email")
        layout.addWidget(self.reg_email)
        
        # Password
        layout.addWidget(QLabel("Password"))
        self.reg_password = QLineEdit()
        self.reg_password.setPlaceholderText("Create a password (min 6 characters)")
        self.reg_password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.reg_password)
        
        # Confirm Password
        layout.addWidget(QLabel("Confirm Password"))
        self.reg_confirm = QLineEdit()
        self.reg_confirm.setPlaceholderText("Confirm your password")
        self.reg_confirm.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.reg_confirm)
        
        layout.addSpacing(10)
        
        # Register button
        register_btn = QPushButton("Create Account")
        register_btn.setMinimumHeight(45)
        register_btn.clicked.connect(self.do_register)
        layout.addWidget(register_btn)
        
        layout.addStretch()
        
        return widget
    
    def do_login(self):
        """Perform login."""
        username = self.login_username.text().strip()
        password = self.login_password.text()
        
        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter username and password")
            return
        
        try:
            result = api.login(username, password)
            self.user_data = result['user']
            self.token = result['token']
            self.accept()
        except Exception as e:
            error_msg = "Invalid credentials"
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_msg = e.response.json().get('error', str(e))
                except:
                    pass
            QMessageBox.critical(self, "Login Failed", error_msg)
    
    def do_register(self):
        """Perform registration."""
        username = self.reg_username.text().strip()
        email = self.reg_email.text().strip()
        password = self.reg_password.text()
        confirm = self.reg_confirm.text()
        
        if not all([username, email, password, confirm]):
            QMessageBox.warning(self, "Error", "Please fill in all fields")
            return
        
        if password != confirm:
            QMessageBox.warning(self, "Error", "Passwords do not match")
            return
        
        if len(password) < 6:
            QMessageBox.warning(self, "Error", "Password must be at least 6 characters")
            return
        
        try:
            result = api.register(username, email, password)
            self.user_data = result['user']
            self.token = result['token']
            self.accept()
        except Exception as e:
            error_msg = "Registration failed"
            if hasattr(e, 'response') and e.response is not None:
                try:
                    errors = e.response.json()
                    error_msg = "; ".join(f"{k}: {v}" for k, v in errors.items() if k != 'message')
                except:
                    pass
            QMessageBox.critical(self, "Registration Failed", error_msg)
