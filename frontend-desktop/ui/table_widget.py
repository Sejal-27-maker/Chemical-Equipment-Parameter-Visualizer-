"""
Data Table Widget for displaying equipment data.
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class TableWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.data = []
        self.filtered_data = []
        self.current_page = 0
        self.items_per_page = 15
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 0)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("Equipment Data")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        header.addWidget(title)
        
        self.count_label = QLabel("0 records")
        header.addWidget(self.count_label)
        header.addStretch()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search...")
        self.search_input.setMaximumWidth(200)
        self.search_input.textChanged.connect(self.filter_data)
        header.addWidget(self.search_input)
        layout.addLayout(header)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Type", "Flowrate", "Pressure", "Temp"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        layout.addWidget(self.table)
        
        # Pagination
        pag = QHBoxLayout()
        self.page_label = QLabel("Page 1 of 1")
        pag.addWidget(self.page_label)
        pag.addStretch()
        self.prev_btn = QPushButton("← Prev")
        self.prev_btn.clicked.connect(self.prev_page)
        pag.addWidget(self.prev_btn)
        self.next_btn = QPushButton("Next →")
        self.next_btn.clicked.connect(self.next_page)
        pag.addWidget(self.next_btn)
        layout.addLayout(pag)
    
    def update_data(self, data):
        self.data = data
        self.current_page = 0
        self.filter_data()
    
    def filter_data(self):
        term = self.search_input.text().lower()
        self.filtered_data = [i for i in self.data if term in i.get('equipment_name', '').lower() or term in i.get('equipment_type', '').lower()] if term else self.data.copy()
        self.current_page = 0
        self.refresh_table()
    
    def refresh_table(self):
        self.table.setRowCount(0)
        total = len(self.filtered_data)
        pages = max(1, (total + self.items_per_page - 1) // self.items_per_page)
        start = self.current_page * self.items_per_page
        page_data = self.filtered_data[start:start + self.items_per_page]
        self.table.setRowCount(len(page_data))
        for row, item in enumerate(page_data):
            self.table.setItem(row, 0, QTableWidgetItem(item.get('equipment_name', '')))
            self.table.setItem(row, 1, QTableWidgetItem(item.get('equipment_type', '')))
            self.table.setItem(row, 2, QTableWidgetItem(f"{item.get('flowrate', 0):.1f}"))
            self.table.setItem(row, 3, QTableWidgetItem(f"{item.get('pressure', 0):.1f}"))
            self.table.setItem(row, 4, QTableWidgetItem(f"{item.get('temperature', 0):.1f}"))
        self.count_label.setText(f"{total} records")
        self.page_label.setText(f"Page {self.current_page + 1} of {pages}")
        self.prev_btn.setEnabled(self.current_page > 0)
        self.next_btn.setEnabled(self.current_page < pages - 1)
    
    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.refresh_table()
    
    def next_page(self):
        pages = max(1, (len(self.filtered_data) + self.items_per_page - 1) // self.items_per_page)
        if self.current_page < pages - 1:
            self.current_page += 1
            self.refresh_table()
