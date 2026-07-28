"""
Enterprise PDF Generator using ReportLab.
Generates professional PDF Payslips and Monthly HR Reports.
"""

from pathlib import Path
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, HRFlowable
from config.app_config import EXPORTS_DIR, COMPANY_NAME
from models.payroll import Payroll
from utils.logger import get_logger

logger = get_logger()

class PDFGenerator:
    """Enterprise PDF Document Generator."""

    @staticmethod
    def generate_payslip_pdf(pay: Payroll) -> Path:
        """Generates a clean PDF Payslip for an employee."""
        filename = f"Payslip_{pay.emp_code or 'EMP'}_{pay.pay_period_year}_{pay.pay_period_month:02d}.pdf"
        output_path = EXPORTS_DIR / filename

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            rightMargin=36, leftMargin=36,
            topMargin=36, bottomMargin=36
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "CompanyHeader",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=22,
            textColor=colors.HexColor("#1E293B"),
            spaceAfter=4
        )

        sub_style = ParagraphStyle(
            "SubHeader",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            textColor=colors.HexColor("#64748B"),
            spaceAfter=15
        )

        section_heading = ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            textColor=colors.HexColor("#2563EB"),
            spaceBefore=10,
            spaceAfter=8
        )

        story = []

        # 1. Header Banner
        story.append(Paragraph(f"⚡ {COMPANY_NAME}", title_style))
        months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        month_name = months[pay.pay_period_month - 1]
        story.append(Paragraph(f"Official Employee Payslip — {month_name} {pay.pay_period_year}", sub_style))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#3B82F6"), spaceAfter=15))

        # 2. Employee Info Table
        emp_info_data = [
            [Paragraph("<b>Employee ID:</b>", styles["Normal"]), Paragraph(pay.emp_code or str(pay.employee_id), styles["Normal"]),
             Paragraph("<b>Pay Period:</b>", styles["Normal"]), Paragraph(f"{month_name} {pay.pay_period_year}", styles["Normal"])],
            [Paragraph("<b>Employee Name:</b>", styles["Normal"]), Paragraph(pay.employee_name or "N/A", styles["Normal"]),
             Paragraph("<b>Department:</b>", styles["Normal"]), Paragraph(pay.department_name or "General", styles["Normal"])],
            [Paragraph("<b>Status:</b>", styles["Normal"]), Paragraph(f"<font color='#059669'><b>{pay.status}</b></font>", styles["Normal"]),
             Paragraph("<b>Generated On:</b>", styles["Normal"]), Paragraph(pay.processed_at or "Today", styles["Normal"])]
        ]

        info_table = Table(emp_info_data, colWidths=[110, 160, 110, 160])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 15))

        # 3. Earnings & Deductions Breakdown
        story.append(Paragraph("Salary & Compensation Breakdown", section_heading))

        pay_details = [
            [Paragraph("<b>EARNINGS</b>", styles["Normal"]), Paragraph("<b>AMOUNT ($)</b>", styles["Normal"]),
             Paragraph("<b>DEDUCTIONS</b>", styles["Normal"]), Paragraph("<b>AMOUNT ($)</b>", styles["Normal"])],
            ["Basic Salary", f"${pay.basic_salary:,.2f}", "Income Tax", f"${pay.tax_deduction:,.2f}"],
            ["Overtime Pay", f"${pay.overtime_pay:,.2f}", "Late Deductions", f"${pay.late_deduction:,.2f}"],
            ["Allowances", f"${pay.allowance:,.2f}", "Leave Deductions", f"${pay.leave_deduction:,.2f}"],
            ["Bonuses", f"${pay.bonus:,.2f}", "Other Deductions", f"${pay.other_deductions:,.2f}"],
            [Paragraph("<b>GROSS SALARY</b>", styles["Normal"]), Paragraph(f"<b>${pay.gross_salary:,.2f}</b>", styles["Normal"]),
             Paragraph("<b>TOTAL DEDUCTIONS</b>", styles["Normal"]), Paragraph(f"<b>${pay.total_deductions:,.2f}</b>", styles["Normal"])]
        ]

        breakdown_table = Table(pay_details, colWidths=[160, 110, 160, 110])
        breakdown_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E2E8F0')),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#F1F5F9')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
            ('ALIGN', (3, 1), (3, -1), 'RIGHT'),
        ]))
        story.append(breakdown_table)
        story.append(Spacer(1, 20))

        # 4. Net Salary Highlight Banner
        net_data = [
            [Paragraph("<b>NET TAKE-HOME SALARY</b>", ParagraphStyle("NetLbl", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=13, textColor=colors.white)),
             Paragraph(f"<b>${pay.net_salary:,.2f}</b>", ParagraphStyle("NetVal", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=16, textColor=colors.white, alignment=2))]
        ]
        net_table = Table(net_data, colWidths=[300, 240])
        net_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#2563EB')),
            ('PADDING', (0, 0), (-1, -1), 10),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(net_table)

        story.append(Spacer(1, 40))
        story.append(Paragraph("This is a computer-generated payslip. No physical signature is required.", sub_style))

        doc.build(story)
        logger.info(f"Generated payslip PDF: {output_path}")
        return output_path
