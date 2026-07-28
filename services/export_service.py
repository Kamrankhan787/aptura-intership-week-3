"""
Export Service — CSV and PDF Report Generation.
"""

import csv
from pathlib import Path
from datetime import date
from typing import List, Dict, Any, Optional
from config.app_config import EXPORTS_DIR
from utils.logger import get_logger

logger = get_logger()


class ExportService:
    """Handles CSV and PDF export of HRMS reports."""

    @staticmethod
    def export_to_csv(data: List[Dict[str, Any]], filename: str, fieldnames: Optional[List[str]] = None) -> Path:
        """Writes a list of dicts to a CSV file in the exports directory."""
        if not data:
            raise ValueError("No data to export.")

        output_path = EXPORTS_DIR / f"{filename}_{date.today().isoformat()}.csv"
        keys = fieldnames or list(data[0].keys())

        with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=keys, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(data)

        logger.info(f"CSV exported: {output_path}")
        return output_path

    @staticmethod
    def generate_summary_report_pdf(title: str, data: List[Dict[str, Any]], columns: List[Dict[str, str]], filename: str) -> Path:
        """Generates a styled tabular PDF report using ReportLab."""
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        )
        from config.app_config import COMPANY_NAME

        output_path = EXPORTS_DIR / f"{filename}_{date.today().isoformat()}.pdf"
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            rightMargin=36, leftMargin=36,
            topMargin=36, bottomMargin=36
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=18,
            textColor=colors.HexColor("#1E293B"),
            spaceAfter=4
        )
        sub_style = ParagraphStyle(
            "SubTitle",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            textColor=colors.HexColor("#64748B"),
            spaceAfter=12
        )
        cell_style = ParagraphStyle(
            "Cell",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8,
            textColor=colors.HexColor("#0F172A")
        )

        story = []
        story.append(Paragraph(f"⚡ {COMPANY_NAME}", title_style))
        story.append(Paragraph(f"{title}  —  Generated: {date.today().isoformat()}", sub_style))
        story.append(HRFlowable(width="100%", thickness=1.2, color=colors.HexColor("#3B82F6"), spaceAfter=12))

        # Header row
        col_keys = [c["key"] for c in columns]
        col_titles = [c["title"] for c in columns]
        col_widths = [c.get("width", 80) for c in columns]

        table_data = [col_titles]
        for row in data:
            table_data.append([str(row.get(k, "")) for k in col_keys])

        pdf_table = Table(table_data, colWidths=col_widths, repeatRows=1)
        pdf_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8FAFC")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8FAFC"), colors.HexColor("#EFF6FF")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("FONTSIZE", (0, 1), (-1, -1), 8),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))

        story.append(pdf_table)
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"Total Records: {len(data)}", sub_style))

        doc.build(story)
        logger.info(f"PDF report generated: {output_path}")
        return output_path
