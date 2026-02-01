"""
History Widget for viewing past upload sessions.
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from datetime import datetime

from services.api import api


class HistoryWidget(QWidget):
    session_selected = pyqtSignal(dict)
    session_deleted = pyqtSignal(int)
    
    def __init__(self):
        super().__init__()
        self.sessions = []
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("Upload History")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        layout.addWidget(title)
        
        subtitle = QLabel("Your last 5 uploaded datasets")
        subtitle.setObjectName("muted")
        layout.addWidget(subtitle)
        
        # List
        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self.on_item_clicked)
        layout.addWidget(self.list_widget)
        
        # Info
        info = QLabel("💡 Only the last 5 uploads are stored. Older sessions are automatically removed.")
        info.setStyleSheet("color: #64748b; font-size: 12px; padding: 10px; background: #0f172a; border-radius: 5px;")
        info.setWordWrap(True)
        layout.addWidget(info)
    
    def update_sessions(self, sessions):
        self.sessions = sessions
        self.list_widget.clear()
        
        if not sessions:
            item = QListWidgetItem("No upload history yet")
            item.setFlags(Qt.NoItemFlags)
            self.list_widget.addItem(item)
            return
        
        for session in sessions:
            date_str = session.get('uploaded_at', '')
            try:
                dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                formatted = dt.strftime('%Y-%m-%d %H:%M')
            except:
                formatted = date_str
            
            text = f"📄 {session.get('filename', 'Unknown')}\n"
            text += f"   {formatted} • {session.get('total_count', 0)} records\n"
            text += f"   Flow: {session.get('avg_flowrate', 0):.1f} | Pres: {session.get('avg_pressure', 0):.1f} | Temp: {session.get('avg_temperature', 0):.1f}"
            
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, session)
            self.list_widget.addItem(item)
    
    def on_item_clicked(self, item):
        session = item.data(Qt.UserRole)
        if session:
            self.session_selected.emit(session)
    
    def delete_session(self, session_id):
        try:
            api.delete_session(session_id)
            self.session_deleted.emit(session_id)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to delete: {str(e)}")
