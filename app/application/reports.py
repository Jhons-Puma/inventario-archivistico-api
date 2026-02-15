from io import BytesIO
from typing import List
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from app.domain.schemas import ExpedienteResponse


class ReportService:
    """Service for generating PDF reports of Expedientes."""

    def generate_expedientes_report(
        self,
        expedientes: List[ExpedienteResponse],
        title: str = "Reporte de Expedientes",
    ) -> BytesIO:
        """
        Generates a PDF report with a table of all expedientes.
        Returns a BytesIO buffer containing the PDF.
        """
        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=1.5 * cm,
            leftMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm,
        )

        elements = []
        styles = getSampleStyleSheet()

        # --- Custom Styles ---
        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Heading1"],
            fontSize=18,
            alignment=TA_CENTER,
            spaceAfter=6,
            textColor=colors.HexColor("#1a237e"),
        )

        subtitle_style = ParagraphStyle(
            "ReportSubtitle",
            parent=styles["Normal"],
            fontSize=9,
            alignment=TA_CENTER,
            textColor=colors.grey,
            spaceAfter=14,
        )

        cell_style = ParagraphStyle(
            "CellStyle",
            parent=styles["Normal"],
            fontSize=7,
            leading=9,
        )

        # --- Header ---
        elements.append(Paragraph(title, title_style))
        generated_at = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        elements.append(
            Paragraph(f"Generado el: {generated_at} | Total de registros: {len(expedientes)}", subtitle_style)
        )

        # --- Table Data ---
        headers = [
            "N° Expediente",
            "Fecha Registro",
            "Tipo Doc.",
            "N° Documento",
            "Solicitante",
            "DNI",
            "Asunto",
            "Dirigido a",
            "Folios",
            "Archivado con",
            "Observaciones",
        ]

        table_data = [headers]

        # Sort by year (ascending), then by number (ascending)
        def sort_key(exp):
            parts = str(exp.id_expediente).split("-")
            if len(parts) == 2:
                try:
                    num = int(parts[0])
                    year = int(parts[1])
                    return (year, num)
                except ValueError:
                    pass
            return (0, str(exp.id_expediente))

        expedientes_sorted = sorted(expedientes, key=sort_key)

        for exp in expedientes_sorted:
            row = [
                Paragraph(str(exp.id_expediente), cell_style),
                Paragraph(str(exp.fecha_registro), cell_style),
                Paragraph(str(exp.tipo_documento), cell_style),
                Paragraph(str(exp.num_documento), cell_style),
                Paragraph(str(exp.nombre_solicitante), cell_style),
                Paragraph(str(exp.dni_solicitante), cell_style),
                Paragraph(str(exp.asunto), cell_style),
                Paragraph(str(exp.dirigido_a), cell_style),
                Paragraph(str(exp.folios), cell_style),
                Paragraph(str(exp.archivado_con or "—"), cell_style),
                Paragraph(str(exp.observaciones or "—"), cell_style),
            ]
            table_data.append(row)

        # --- Column Widths (landscape A4 usable width ~ 25.7 cm) ---
        col_widths = [
            2.2 * cm,   # N° Expediente
            2.0 * cm,   # Fecha
            1.8 * cm,   # Tipo Doc
            2.0 * cm,   # N° Documento
            3.0 * cm,   # Solicitante
            1.8 * cm,   # DNI
            3.5 * cm,   # Asunto
            2.5 * cm,   # Dirigido a
            1.2 * cm,   # Folios
            2.2 * cm,   # Archivado con
            3.5 * cm,   # Observaciones
        ]

        table = Table(table_data, colWidths=col_widths, repeatRows=1)

        # --- Table Style ---
        table.setStyle(
            TableStyle(
                [
                    # Header row
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a237e")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 7),
                    ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
                    ("TOPPADDING", (0, 0), (-1, 0), 6),
                    # Data rows
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 1), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
                    ("TOPPADDING", (0, 1), (-1, -1), 4),
                    # Grid
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
                    # Alternate row colors
                    *[
                        ("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f5f5f5"))
                        for i in range(2, len(table_data), 2)
                    ],
                ]
            )
        )

        elements.append(table)

        # --- Footer spacer ---
        elements.append(Spacer(1, 0.5 * cm))
        footer_style = ParagraphStyle(
            "Footer",
            parent=styles["Normal"],
            fontSize=7,
            alignment=TA_CENTER,
            textColor=colors.grey,
        )
        elements.append(
            Paragraph("— Inventario Archivístico | Reporte generado automáticamente —", footer_style)
        )

        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        return buffer
