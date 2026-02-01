"""
Utility functions for CSV processing and PDF generation.
"""
import pandas as pd
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart


def parse_csv(file):
    """
    Parse CSV file and return DataFrame.
    Expected columns: Equipment Name, Type, Flowrate, Pressure, Temperature
    """
    try:
        df = pd.read_csv(file)
        
        # Normalize column names
        df.columns = df.columns.str.strip()
        
        # Map possible column name variations
        column_mapping = {
            'Equipment Name': 'equipment_name',
            'equipment name': 'equipment_name',
            'Name': 'equipment_name',
            'Type': 'equipment_type',
            'type': 'equipment_type',
            'Equipment Type': 'equipment_type',
            'Flowrate': 'flowrate',
            'flowrate': 'flowrate',
            'Flow Rate': 'flowrate',
            'flow_rate': 'flowrate',
            'Pressure': 'pressure',
            'pressure': 'pressure',
            'Temperature': 'temperature',
            'temperature': 'temperature',
            'Temp': 'temperature',
        }
        
        df = df.rename(columns=column_mapping)
        
        # Validate required columns
        required_columns = ['equipment_name', 'equipment_type', 'flowrate', 'pressure', 'temperature']
        missing = [col for col in required_columns if col not in df.columns]
        
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")
        
        # Convert numeric columns
        df['flowrate'] = pd.to_numeric(df['flowrate'], errors='coerce')
        df['pressure'] = pd.to_numeric(df['pressure'], errors='coerce')
        df['temperature'] = pd.to_numeric(df['temperature'], errors='coerce')
        
        # Drop rows with NaN values
        df = df.dropna()
        
        return df
    
    except Exception as e:
        raise ValueError(f"Error parsing CSV: {str(e)}")


def calculate_statistics(df):
    """
    Calculate summary statistics from DataFrame.
    Returns dict with total count, averages, and type distribution.
    """
    stats = {
        'total_count': len(df),
        'avg_flowrate': round(df['flowrate'].mean(), 2) if len(df) > 0 else 0,
        'avg_pressure': round(df['pressure'].mean(), 2) if len(df) > 0 else 0,
        'avg_temperature': round(df['temperature'].mean(), 2) if len(df) > 0 else 0,
        'type_distribution': df['equipment_type'].value_counts().to_dict(),
    }
    
    # Calculate per-type statistics
    type_stats = df.groupby('equipment_type').agg({
        'flowrate': 'mean',
        'pressure': 'mean',
        'temperature': 'mean'
    }).round(2).to_dict('index')
    
    stats['type_statistics'] = type_stats
    
    return stats


def generate_pdf_report(session, equipment_data):
    """
    Generate a PDF report for an upload session.
    Returns BytesIO object containing PDF.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.HexColor('#1a365d')
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceBefore=20,
        spaceAfter=10,
        textColor=colors.HexColor('#2c5282')
    )
    
    elements = []
    
    # Title
    elements.append(Paragraph("Chemical Equipment Report", title_style))
    elements.append(Paragraph(f"File: {session.filename}", styles['Normal']))
    elements.append(Paragraph(f"Generated: {session.uploaded_at.strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Summary Statistics
    elements.append(Paragraph("Summary Statistics", heading_style))
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Equipment Count', str(session.total_count)],
        ['Average Flowrate', f"{session.avg_flowrate:.2f}"],
        ['Average Pressure', f"{session.avg_pressure:.2f}"],
        ['Average Temperature', f"{session.avg_temperature:.2f}"],
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ebf8ff')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#4299e1')),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 20))
    
    # Type Distribution
    elements.append(Paragraph("Equipment Type Distribution", heading_style))
    
    type_data = [['Equipment Type', 'Count']]
    for eq_type, count in session.type_distribution.items():
        type_data.append([eq_type, str(count)])
    
    type_table = Table(type_data, colWidths=[3*inch, 2*inch])
    type_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f0fff4')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#48bb78')),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
    ]))
    elements.append(type_table)
    elements.append(Spacer(1, 20))
    
    # Equipment Data Table
    elements.append(Paragraph("Equipment Data", heading_style))
    
    eq_data = [['Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']]
    for eq in equipment_data[:50]:  # Limit to 50 rows for PDF
        eq_data.append([
            eq.equipment_name[:20],  # Truncate long names
            eq.equipment_type[:15],
            f"{eq.flowrate:.1f}",
            f"{eq.pressure:.1f}",
            f"{eq.temperature:.1f}"
        ])
    
    eq_table = Table(eq_data, colWidths=[1.5*inch, 1.2*inch, 1*inch, 1*inch, 1*inch])
    eq_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#faf5ff')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#805ad5')),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
    ]))
    elements.append(eq_table)
    
    if len(equipment_data) > 50:
        elements.append(Paragraph(f"... and {len(equipment_data) - 50} more records", styles['Normal']))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer
