from typing import List, Dict, Any
import pandas as pd
import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import datetime


class BOQGenerator:
    """Generate BOQ in various formats"""
    
    def __init__(self, items: List[Dict[str, Any]], totals: Dict[str, float], project_info: Dict[str, Any] = None):
        self.items = items
        self.totals = totals
        self.project_info = project_info or {}
        
    def to_dataframe(self) -> pd.DataFrame:
        """Convert BOQ to pandas DataFrame"""
        df = pd.DataFrame(self.items)
        return df
    
    def to_csv(self) -> str:
        """Export BOQ to CSV format"""
        df = self.to_dataframe()
        return df.to_csv(index=False)
    
    def to_excel(self) -> bytes:
        """Export BOQ to Excel format"""
        df = self.to_dataframe()
        
        # Create Excel writer
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='BOQ Items', index=False)
            
            # Add summary sheet
            summary_data = [
                ['Summary', 'Amount'],
                ['Material Cost', self.totals.get('total_material_cost', 0)],
                ['Labour Cost', self.totals.get('total_labour_cost', 0)],
                ['Equipment Cost', self.totals.get('total_equipment_cost', 0)],
                ['Grand Total', self.totals.get('grand_total', 0)]
            ]
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        output.seek(0)
        return output.getvalue()
    
    def to_pdf(self) -> bytes:
        """Export BOQ to PDF format"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            alignment=1  # Center
        )
        
        # Title
        elements.append(Paragraph("Bill of Quantities (BOQ)", title_style))
        
        # Project Info
        if self.project_info:
            elements.append(Paragraph(f"Project: {self.project_info.get('name', 'N/A')}", styles['Normal']))
            elements.append(Paragraph(f"Date: {datetime.now().strftime('%Y-%m-%d')}", styles['Normal']))
            elements.append(Spacer(1, 20))
        
        # BOQ Items Table
        table_data = [['Item Name', 'Description', 'Quantity', 'Unit', 'Rate', 'Total']]
        
        for item in self.items:
            table_data.append([
                item.get('item_name', ''),
                item.get('description', '')[:50] + '...' if len(item.get('description', '')) > 50 else item.get('description', ''),
                str(item.get('quantity', 0)),
                item.get('unit', ''),
                f"₹{item.get('rate', 0):.2f}",
                f"₹{item.get('total', 0):.2f}"
            ])
        
        # Add totals row
        table_data.append(['', '', '', '', 'Grand Total:', f"₹{self.totals.get('grand_total', 0):.2f}"])
        
        table = Table(table_data, colWidths=[1.5*inch, 2*inch, 0.8*inch, 0.6*inch, 0.8*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 20))
        
        # Summary section
        elements.append(Paragraph("Cost Summary", styles['Heading2']))
        summary_data = [
            ['Category', 'Amount'],
            ['Material Cost', f"₹{self.totals.get('total_material_cost', 0):.2f}"],
            ['Labour Cost', f"₹{self.totals.get('total_labour_cost', 0):.2f}"],
            ['Equipment Cost', f"₹{self.totals.get('total_equipment_cost', 0):.2f}"],
            ['Grand Total', f"₹{self.totals.get('grand_total', 0):.2f}"]
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        elements.append(summary_table)
        
        # Build PDF
        doc.build(elements)
        
        buffer.seek(0)
        return buffer.getvalue()
