"""
File Upload Widget for CSV files.
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QDragEnterEvent, QDropEvent

from services.api import api


class DropZone(QFrame):
    """Drag and drop zone for files."""
    
    file_dropped = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setup_ui()
    
    def setup_ui(self):
        """Set up the drop zone UI."""
        self.setMinimumHeight(200)
        self.setStyleSheet("""
            QFrame {
                background-color: rgba(15, 23, 42, 0.5);
                border: 2px dashed #334155;
                border-radius: 15px;
            }
            QFrame:hover {
                border-color: #3b82f6;
                background-color: rgba(59, 130, 246, 0.1);
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        
        self.icon_label = QLabel("📁")
        self.icon_label.setFont(QFont("Segoe UI", 48))
        self.icon_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.icon_label)
        
        self.text_label = QLabel("Drag and drop your CSV file here\nor click to browse")
        self.text_label.setObjectName("muted")
        self.text_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.text_label)
        
        self.hint_label = QLabel("Supported format: CSV (max 10MB)")
        self.hint_label.setStyleSheet("color: #64748b; font-size: 12px;")
        self.hint_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.hint_label)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("""
                QFrame {
                    background-color: rgba(59, 130, 246, 0.1);
                    border: 2px dashed #3b82f6;
                    border-radius: 15px;
                }
            """)
    
    def dragLeaveEvent(self, event):
        """Handle drag leave."""
        self.setStyleSheet("""
            QFrame {
                background-color: rgba(15, 23, 42, 0.5);
                border: 2px dashed #334155;
                border-radius: 15px;
            }
            QFrame:hover {
                border-color: #3b82f6;
                background-color: rgba(59, 130, 246, 0.1);
            }
        """)
    
    def dropEvent(self, event: QDropEvent):
        """Handle file drop."""
        self.dragLeaveEvent(None)
        
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if file_path.endswith('.csv'):
                self.file_dropped.emit(file_path)
            else:
                QMessageBox.warning(self, "Error", "Please drop a CSV file")
    
    def mousePressEvent(self, event):
        """Handle click to browse."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select CSV File",
            "",
            "CSV Files (*.csv)"
        )
        if file_path:
            self.file_dropped.emit(file_path)


class UploadWidget(QWidget):
    """Widget for uploading CSV files."""
    
    upload_success = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.selected_file = None
        self.setup_ui()
    
    def setup_ui(self):
        """Set up the upload UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("Upload CSV File")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        layout.addWidget(title)
        
        subtitle = QLabel("Upload a CSV file with equipment data (Equipment Name, Type, Flowrate, Pressure, Temperature)")
        subtitle.setObjectName("muted")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)
        
        # Drop zone
        self.drop_zone = DropZone()
        self.drop_zone.file_dropped.connect(self.on_file_selected)
        layout.addWidget(self.drop_zone)
        
        # Selected file info
        self.file_info = QLabel("")
        self.file_info.setAlignment(Qt.AlignCenter)
        self.file_info.setStyleSheet("color: #22c55e; font-weight: bold;")
        layout.addWidget(self.file_info)
        
        # Upload button
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.upload_btn = QPushButton("📤 Upload & Analyze")
        self.upload_btn.setMinimumHeight(50)
        self.upload_btn.setMinimumWidth(200)
        self.upload_btn.setEnabled(False)
        self.upload_btn.clicked.connect(self.do_upload)
        btn_layout.addWidget(self.upload_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # CSV format info
        format_frame = QFrame()
        format_frame.setStyleSheet("""
            QFrame {
                background-color: #0f172a;
                border: 1px solid #334155;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        format_layout = QVBoxLayout(format_frame)
        
        format_title = QLabel("📋 Expected CSV Format")
        format_title.setStyleSheet("color: #94a3b8; font-weight: bold;")
        format_layout.addWidget(format_title)
        
        format_example = QLabel(
            "Equipment Name,Type,Flowrate,Pressure,Temperature\n"
            "Pump-001,Pump,150.5,3.2,45.0\n"
            "Reactor-001,Reactor,75.0,5.5,120.0"
        )
        format_example.setStyleSheet("""
            background-color: #334155;
            padding: 10px;
            border-radius: 5px;
            font-family: Consolas, monospace;
            font-size: 12px;
            color: #64748b;
        """)
        format_layout.addWidget(format_example)
        
        layout.addWidget(format_frame)
        layout.addStretch()
    
    def on_file_selected(self, file_path: str):
        """Handle file selection."""
        import os
        
        file_size = os.path.getsize(file_path)
        if file_size > 10 * 1024 * 1024:  # 10MB
            QMessageBox.warning(self, "Error", "File size must be less than 10MB")
            return
        
        self.selected_file = file_path
        file_name = os.path.basename(file_path)
        file_size_kb = file_size / 1024
        
        self.file_info.setText(f"✓ {file_name} ({file_size_kb:.1f} KB)")
        self.upload_btn.setEnabled(True)
    
    def do_upload(self):
        """Upload the selected file."""
        if not self.selected_file:
            return
        
        self.upload_btn.setEnabled(False)
        self.upload_btn.setText("Uploading...")
        
        try:
            result = api.upload_csv(self.selected_file)
            self.selected_file = None
            self.file_info.setText("")
            self.upload_btn.setText("📤 Upload & Analyze")
            self.upload_success.emit(result)
        except Exception as e:
            error_msg = "Upload failed"
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_msg = e.response.json().get('error', str(e))
                except:
                    pass
            QMessageBox.critical(self, "Error", error_msg)
            self.upload_btn.setEnabled(True)
            self.upload_btn.setText("📤 Upload & Analyze")
