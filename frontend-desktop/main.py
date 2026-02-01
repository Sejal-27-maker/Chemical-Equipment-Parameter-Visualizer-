"""
Chemical Equipment Parameter Visualizer - Desktop Application
Main entry point for the PyQt5 desktop application.
"""
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont, QPalette, QColor
from PyQt5.QtCore import Qt
from ui.main_window import MainWindow


def setup_dark_theme(app):
    """Apply dark theme to the application."""
    app.setStyle('Fusion')
    
    # Dark palette
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(15, 23, 42))
    palette.setColor(QPalette.WindowText, QColor(241, 245, 249))
    palette.setColor(QPalette.Base, QColor(30, 41, 59))
    palette.setColor(QPalette.AlternateBase, QColor(51, 65, 85))
    palette.setColor(QPalette.ToolTipBase, QColor(30, 41, 59))
    palette.setColor(QPalette.ToolTipText, QColor(241, 245, 249))
    palette.setColor(QPalette.Text, QColor(241, 245, 249))
    palette.setColor(QPalette.Button, QColor(51, 65, 85))
    palette.setColor(QPalette.ButtonText, QColor(241, 245, 249))
    palette.setColor(QPalette.BrightText, QColor(255, 255, 255))
    palette.setColor(QPalette.Link, QColor(59, 130, 246))
    palette.setColor(QPalette.Highlight, QColor(59, 130, 246))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(100, 116, 139))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(100, 116, 139))
    
    app.setPalette(palette)
    
    # Global stylesheet
    app.setStyleSheet("""
        QMainWindow, QWidget {
            background-color: #0f172a;
            color: #f1f5f9;
        }
        
        QTabWidget::pane {
            border: 1px solid #334155;
            border-radius: 8px;
            background-color: #1e293b;
        }
        
        QTabBar::tab {
            background-color: #1e293b;
            color: #94a3b8;
            padding: 10px 20px;
            margin-right: 4px;
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
        }
        
        QTabBar::tab:selected {
            background-color: #334155;
            color: #f1f5f9;
        }
        
        QTabBar::tab:hover:!selected {
            background-color: #273449;
        }
        
        QPushButton {
            background-color: #3b82f6;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            font-weight: bold;
        }
        
        QPushButton:hover {
            background-color: #2563eb;
        }
        
        QPushButton:pressed {
            background-color: #1d4ed8;
        }
        
        QPushButton:disabled {
            background-color: #475569;
            color: #94a3b8;
        }
        
        QPushButton#secondary {
            background-color: #334155;
            border: 1px solid #475569;
        }
        
        QPushButton#secondary:hover {
            background-color: #475569;
        }
        
        QPushButton#danger {
            background-color: #ef4444;
        }
        
        QPushButton#danger:hover {
            background-color: #dc2626;
        }
        
        QLineEdit {
            background-color: #0f172a;
            border: 1px solid #334155;
            border-radius: 6px;
            padding: 10px;
            color: #f1f5f9;
        }
        
        QLineEdit:focus {
            border-color: #3b82f6;
        }
        
        QTableWidget {
            background-color: #1e293b;
            border: 1px solid #334155;
            border-radius: 8px;
            gridline-color: #334155;
        }
        
        QTableWidget::item {
            padding: 8px;
            color: #94a3b8;
        }
        
        QTableWidget::item:selected {
            background-color: #3b82f6;
            color: white;
        }
        
        QHeaderView::section {
            background-color: #334155;
            color: #f1f5f9;
            padding: 10px;
            border: none;
            font-weight: bold;
        }
        
        QScrollBar:vertical {
            background-color: #0f172a;
            width: 10px;
            border-radius: 5px;
        }
        
        QScrollBar::handle:vertical {
            background-color: #334155;
            border-radius: 5px;
            min-height: 20px;
        }
        
        QScrollBar::handle:vertical:hover {
            background-color: #475569;
        }
        
        QLabel {
            color: #f1f5f9;
        }
        
        QLabel#muted {
            color: #94a3b8;
        }
        
        QLabel#title {
            font-size: 18px;
            font-weight: bold;
        }
        
        QGroupBox {
            border: 1px solid #334155;
            border-radius: 8px;
            margin-top: 10px;
            padding-top: 10px;
            color: #f1f5f9;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
        }
        
        QListWidget {
            background-color: #1e293b;
            border: 1px solid #334155;
            border-radius: 8px;
        }
        
        QListWidget::item {
            padding: 10px;
            border-bottom: 1px solid #334155;
            color: #f1f5f9;
        }
        
        QListWidget::item:selected {
            background-color: #3b82f6;
        }
        
        QListWidget::item:hover:!selected {
            background-color: #273449;
        }
        
        QMessageBox {
            background-color: #1e293b;
        }
    """)


def main():
    """Main entry point for the application."""
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("Chemical Equipment Visualizer")
    app.setOrganizationName("ChemViz")
    app.setApplicationVersion("1.0.0")
    
    # Set default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Apply dark theme
    setup_dark_theme(app)
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
