"""
Main Window for Chemical Equipment Visualizer Desktop App.
"""
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QLabel, QPushButton, QStackedWidget, QStatusBar, QMessageBox
)
from PyQt5.QtCore import Qt, QSettings
from PyQt5.QtGui import QFont

from .login_dialog import LoginDialog
from .upload_widget import UploadWidget
from .table_widget import TableWidget
from .chart_widget import ChartWidget
from .history_widget import HistoryWidget
from services.api import api


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.settings = QSettings("ChemViz", "ChemicalEquipmentVisualizer")
        self.current_session = None
        self.session_data = None
        
        self.setup_ui()
        self.check_authentication()
    
    def setup_ui(self):
        """Set up the user interface."""
        self.setWindowTitle("Chemical Equipment Visualizer")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        # Central widget with stack
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        # Login page
        self.login_widget = self.create_login_widget()
        self.stacked_widget.addWidget(self.login_widget)
        
        # Main dashboard
        self.dashboard_widget = self.create_dashboard_widget()
        self.stacked_widget.addWidget(self.dashboard_widget)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def create_login_widget(self) -> QWidget:
        """Create the login page widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignCenter)
        
        # Center container
        container = QWidget()
        container.setMaximumWidth(400)
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(20)
        
        # Logo/Title
        title = QLabel("⚗️ Chemical Equipment Visualizer")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        container_layout.addWidget(title)
        
        subtitle = QLabel("Desktop Application")
        subtitle.setObjectName("muted")
        subtitle.setAlignment(Qt.AlignCenter)
        container_layout.addWidget(subtitle)
        
        container_layout.addSpacing(30)
        
        # Login button
        login_btn = QPushButton("🔐 Login to Continue")
        login_btn.setMinimumHeight(50)
        login_btn.clicked.connect(self.show_login_dialog)
        container_layout.addWidget(login_btn)
        
        # Register button
        register_btn = QPushButton("📝 Create New Account")
        register_btn.setObjectName("secondary")
        register_btn.setMinimumHeight(50)
        register_btn.clicked.connect(lambda: self.show_login_dialog(register=True))
        container_layout.addWidget(register_btn)
        
        layout.addWidget(container)
        return widget
    
    def create_dashboard_widget(self) -> QWidget:
        """Create the main dashboard widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QHBoxLayout()
        
        title = QLabel("⚗️ Chemical Equipment Visualizer")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        header.addWidget(title)
        
        header.addStretch()
        
        self.user_label = QLabel("👤 User")
        self.user_label.setObjectName("muted")
        header.addWidget(self.user_label)
        
        logout_btn = QPushButton("Logout")
        logout_btn.setObjectName("secondary")
        logout_btn.clicked.connect(self.logout)
        header.addWidget(logout_btn)
        
        layout.addLayout(header)
        layout.addSpacing(20)
        
        # Tab Widget
        self.tabs = QTabWidget()
        
        # Upload Tab
        self.upload_widget = UploadWidget()
        self.upload_widget.upload_success.connect(self.on_upload_success)
        self.tabs.addTab(self.upload_widget, "📤 Upload")
        
        # Data & Charts Tab
        self.data_tab = QWidget()
        data_layout = QVBoxLayout(self.data_tab)
        
        # Stats row
        self.stats_widget = self.create_stats_widget()
        data_layout.addWidget(self.stats_widget)
        
        # Download button
        btn_layout = QHBoxLayout()
        self.download_btn = QPushButton("📄 Download PDF Report")
        self.download_btn.clicked.connect(self.download_report)
        self.download_btn.setEnabled(False)
        btn_layout.addWidget(self.download_btn)
        btn_layout.addStretch()
        data_layout.addLayout(btn_layout)
        
        # Charts
        self.chart_widget = ChartWidget()
        data_layout.addWidget(self.chart_widget)
        
        # Table
        self.table_widget = TableWidget()
        data_layout.addWidget(self.table_widget)
        
        self.tabs.addTab(self.data_tab, "📊 Data & Charts")
        
        # History Tab
        self.history_widget = HistoryWidget()
        self.history_widget.session_selected.connect(self.load_session)
        self.history_widget.session_deleted.connect(self.on_session_deleted)
        self.tabs.addTab(self.history_widget, "📜 History")
        
        layout.addWidget(self.tabs)
        
        return widget
    
    def create_stats_widget(self) -> QWidget:
        """Create stats display widget."""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setSpacing(15)
        
        self.stat_labels = {}
        
        stat_items = [
            ("total", "📦 Total Equipment", "0"),
            ("flowrate", "💨 Avg Flowrate", "0.0"),
            ("pressure", "📊 Avg Pressure", "0.0"),
            ("temperature", "🌡️ Avg Temperature", "0.0"),
        ]
        
        for key, label, default in stat_items:
            card = QWidget()
            card.setStyleSheet("""
                QWidget {
                    background-color: #1e293b;
                    border: 1px solid #334155;
                    border-radius: 10px;
                    padding: 15px;
                }
            """)
            card_layout = QVBoxLayout(card)
            
            value_label = QLabel(default)
            value_label.setFont(QFont("Segoe UI", 24, QFont.Bold))
            value_label.setAlignment(Qt.AlignCenter)
            card_layout.addWidget(value_label)
            
            title_label = QLabel(label)
            title_label.setObjectName("muted")
            title_label.setAlignment(Qt.AlignCenter)
            card_layout.addWidget(title_label)
            
            self.stat_labels[key] = value_label
            layout.addWidget(card)
        
        return widget
    
    def check_authentication(self):
        """Check if user has saved credentials."""
        token = self.settings.value("auth_token")
        if token:
            api.set_token(token)
            try:
                user = api.get_current_user()
                self.user_label.setText(f"👤 {user['username']}")
                self.stacked_widget.setCurrentIndex(1)
                self.refresh_history()
            except:
                self.settings.remove("auth_token")
                api.clear_token()
    
    def show_login_dialog(self, register=False):
        """Show login/register dialog."""
        dialog = LoginDialog(self, register_mode=register)
        if dialog.exec_():
            user = dialog.user_data
            token = dialog.token
            
            self.settings.setValue("auth_token", token)
            self.user_label.setText(f"👤 {user['username']}")
            self.stacked_widget.setCurrentIndex(1)
            self.refresh_history()
            self.status_bar.showMessage(f"Welcome, {user['username']}!")
    
    def logout(self):
        """Logout user."""
        api.logout()
        self.settings.remove("auth_token")
        self.current_session = None
        self.session_data = None
        self.stacked_widget.setCurrentIndex(0)
        self.status_bar.showMessage("Logged out")
    
    def on_upload_success(self, session_data):
        """Handle successful upload."""
        self.current_session = session_data['session']
        self.load_session(self.current_session)
        self.refresh_history()
        self.tabs.setCurrentIndex(1)
        self.status_bar.showMessage(f"Uploaded {self.current_session['total_count']} records")
    
    def load_session(self, session):
        """Load session data and update display."""
        try:
            self.current_session = session
            self.session_data = api.get_session_detail(session['id'])
            self.update_display()
            self.download_btn.setEnabled(True)
            self.tabs.setCurrentIndex(1)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load session: {str(e)}")
    
    def update_display(self):
        """Update all display widgets with current data."""
        if not self.session_data:
            return
        
        # Update stats
        self.stat_labels["total"].setText(str(self.session_data.get("total_count", 0)))
        self.stat_labels["flowrate"].setText(f"{self.session_data.get('avg_flowrate', 0):.1f}")
        self.stat_labels["pressure"].setText(f"{self.session_data.get('avg_pressure', 0):.1f}")
        self.stat_labels["temperature"].setText(f"{self.session_data.get('avg_temperature', 0):.1f}")
        
        # Update charts
        self.chart_widget.update_charts(self.session_data)
        
        # Update table
        self.table_widget.update_data(self.session_data.get("equipment_data", []))
    
    def refresh_history(self):
        """Refresh history list."""
        try:
            sessions = api.get_history()
            self.history_widget.update_sessions(sessions)
        except Exception as e:
            print(f"Error refreshing history: {e}")
    
    def on_session_deleted(self, session_id):
        """Handle session deletion."""
        if self.current_session and self.current_session.get('id') == session_id:
            self.current_session = None
            self.session_data = None
            self.download_btn.setEnabled(False)
        self.refresh_history()
        self.status_bar.showMessage("Session deleted")
    
    def download_report(self):
        """Download PDF report for current session."""
        if not self.current_session:
            return
        
        try:
            from PyQt5.QtWidgets import QFileDialog
            
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save PDF Report",
                f"equipment_report_{self.current_session['id']}.pdf",
                "PDF Files (*.pdf)"
            )
            
            if file_path:
                pdf_data = api.get_report(self.current_session['id'])
                with open(file_path, 'wb') as f:
                    f.write(pdf_data)
                self.status_bar.showMessage(f"Report saved to {file_path}")
                QMessageBox.information(self, "Success", "PDF report saved successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to download report: {str(e)}")
