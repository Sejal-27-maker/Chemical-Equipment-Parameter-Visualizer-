"""
Chart Widget using Matplotlib for data visualization.
"""
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt


class ChartWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 10)
        
        # Pie chart
        self.pie_figure = Figure(figsize=(5, 4), facecolor='#1e293b')
        self.pie_canvas = FigureCanvas(self.pie_figure)
        layout.addWidget(self.pie_canvas)
        
        # Bar chart
        self.bar_figure = Figure(figsize=(6, 4), facecolor='#1e293b')
        self.bar_canvas = FigureCanvas(self.bar_figure)
        layout.addWidget(self.bar_canvas)
    
    def update_charts(self, data):
        self.draw_pie_chart(data.get('type_distribution', {}))
        self.draw_bar_chart(data.get('equipment_data', []))
    
    def draw_pie_chart(self, distribution):
        self.pie_figure.clear()
        ax = self.pie_figure.add_subplot(111)
        ax.set_facecolor('#1e293b')
        
        if not distribution:
            ax.text(0.5, 0.5, 'No Data', ha='center', va='center', color='#94a3b8', fontsize=14)
            self.pie_canvas.draw()
            return
        
        labels = list(distribution.keys())
        values = list(distribution.values())
        colors = ['#3B82F6', '#8B5CF6', '#22C55E', '#F59E0B', '#EF4444', '#06B6D4', '#EC4899', '#10B981']
        
        wedges, texts, autotexts = ax.pie(
            values, labels=labels, autopct='%1.1f%%',
            colors=colors[:len(labels)], textprops={'color': '#f1f5f9', 'fontsize': 9}
        )
        ax.set_title('Equipment Type Distribution', color='#f1f5f9', fontsize=12, fontweight='bold')
        self.pie_canvas.draw()
    
    def draw_bar_chart(self, equipment_data):
        self.bar_figure.clear()
        ax = self.bar_figure.add_subplot(111)
        ax.set_facecolor('#1e293b')
        
        if not equipment_data:
            ax.text(0.5, 0.5, 'No Data', ha='center', va='center', color='#94a3b8', fontsize=14)
            self.bar_canvas.draw()
            return
        
        # Group by type
        type_stats = {}
        for item in equipment_data:
            t = item.get('equipment_type', 'Unknown')
            if t not in type_stats:
                type_stats[t] = {'flowrate': [], 'pressure': [], 'temp': []}
            type_stats[t]['flowrate'].append(item.get('flowrate', 0))
            type_stats[t]['pressure'].append(item.get('pressure', 0))
            type_stats[t]['temp'].append(item.get('temperature', 0))
        
        labels = list(type_stats.keys())[:8]
        avg_flow = [sum(type_stats[t]['flowrate'])/len(type_stats[t]['flowrate']) for t in labels]
        avg_pres = [sum(type_stats[t]['pressure'])/len(type_stats[t]['pressure']) for t in labels]
        avg_temp = [sum(type_stats[t]['temp'])/len(type_stats[t]['temp']) for t in labels]
        
        x = range(len(labels))
        w = 0.25
        
        ax.bar([i - w for i in x], avg_flow, w, label='Flowrate', color='#3B82F6')
        ax.bar(x, avg_pres, w, label='Pressure', color='#8B5CF6')
        ax.bar([i + w for i in x], avg_temp, w, label='Temperature', color='#22C55E')
        
        ax.set_xticks(x)
        ax.set_xticklabels([l[:10] for l in labels], rotation=45, ha='right', color='#94a3b8', fontsize=8)
        ax.set_title('Avg Parameters by Type', color='#f1f5f9', fontsize=12, fontweight='bold')
        ax.legend(facecolor='#334155', labelcolor='#f1f5f9', fontsize=8)
        ax.tick_params(colors='#94a3b8')
        for spine in ax.spines.values():
            spine.set_color('#334155')
        
        self.bar_figure.tight_layout()
        self.bar_canvas.draw()
