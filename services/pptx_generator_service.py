"""
Servicio Generador de Presentaciones PowerPoint para Steering Committee
Bounded Context: Executive_Reporting
Tecnología: python-pptx
"""

import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# Paleta de colores corporativos
COLOR_NAVY = RGBColor(0x1F, 0x4E, 0x79)
COLOR_LIGHT_BLUE = RGBColor(0x2F, 0x55, 0x97)
COLOR_SLATE = RGBColor(0x59, 0x59, 0x59)
COLOR_ACCENT = RGBColor(0xED, 0x7D, 0x31)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COLOR_BG_CARD = RGBColor(0xF2, 0xF4, 0xF8)
COLOR_BORDER_CARD = RGBColor(0xD9, 0xE1, 0xF2)


class PPTXSteeringGenerator:
    def __init__(self, template_path: Optional[str] = None):
        self.template_path = template_path
        if template_path and os.path.exists(template_path):
            self.prs = Presentation(template_path)
        else:
            self.prs = Presentation()
            self.prs.slide_width = Inches(13.333)  # Formato 16:9
            self.prs.slide_height = Inches(7.5)

    def _add_header(self, slide, title_text: str, subtitle_text: str = "Steering Committee — Seguimiento de Servicio y Proyecto"):
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(1.0))
        tf = header_box.text_frame
        tf.word_wrap = True
        p_title = tf.paragraphs[0]
        p_title.text = title_text
        p_title.font.name = "Segoe UI"
        p_title.font.size = Pt(24)
        p_title.font.bold = True
        p_title.font.color.rgb = COLOR_NAVY

        p_sub = tf.add_paragraph()
        p_sub.text = subtitle_text
        p_sub.font.name = "Segoe UI"
        p_sub.font.size = Pt(11)
        p_sub.font.color.rgb = COLOR_SLATE

    def _create_kpi_card(self, slide, left: float, top: float, width: float, height: float, title: str, main_val: str, footer_text: str, color_accent: RGBColor = COLOR_NAVY):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shape.fill.solid()
        shape.fill.fore_color.rgb = COLOR_BG_CARD
        shape.line.color.rgb = COLOR_BORDER_CARD
        shape.line.width = Pt(1.5)

        tb = slide.shapes.add_textbox(Inches(left + 0.15), Inches(top + 0.15), Inches(width - 0.3), Inches(height - 0.3))
        tf = tb.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = title.upper()
        p1.font.name = "Segoe UI"
        p1.font.size = Pt(10)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_SLATE

        p2 = tf.add_paragraph()
        p2.text = main_val
        p2.font.name = "Segoe UI"
        p2.font.size = Pt(28)
        p2.font.bold = True
        p2.font.color.rgb = color_accent

        p3 = tf.add_paragraph()
        p3.text = footer_text
        p3.font.name = "Segoe UI"
        p3.font.size = Pt(10)
        p3.font.color.rgb = COLOR_SLATE

    def generate_presentation(self, data: Dict[str, Any], output_path: str):
        blank_slide_layout = self.prs.slide_layouts[6]

        # ── Diapositiva 1: Portada ────────────────────────────────────────────
        slide1 = self.prs.slides.add_slide(blank_slide_layout)
        # Fondo oscuro elegante para portada
        bg = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = COLOR_NAVY
        bg.line.fill.background()

        tb1 = slide1.shapes.add_textbox(Inches(1.2), Inches(2.3), Inches(11.0), Inches(3.0))
        tf1 = tb1.text_frame
        p_h1 = tf1.paragraphs[0]
        p_h1.text = "Comité de Dirección (Steering Committee)"
        p_h1.font.name = "Segoe UI"
        p_h1.font.size = Pt(36)
        p_h1.font.bold = True
        p_h1.font.color.rgb = COLOR_WHITE

        p_h2 = tf1.add_paragraph()
        p_h2.text = f"Informe Mensual de Rendimiento de Servicio y Gestión de Proyecto — {data.get('period_month', '2026-09')}"
        p_h2.font.name = "Segoe UI"
        p_h2.font.size = Pt(18)
        p_h2.font.color.rgb = COLOR_ACCENT

        p_h3 = tf1.add_paragraph()
        p_h3.text = f"Presentado conjuntamente por Cliente y Proveedor | Fecha de Sesión: {datetime.now().strftime('%d de %B de %Y')}"
        p_h3.font.name = "Segoe UI"
        p_h3.font.size = Pt(12)
        p_h3.font.color.rgb = COLOR_WHITE

        # ── Diapositiva 2: Resumen Ejecutivo y Salud del Servicio ─────────────
        slide2 = self.prs.slides.add_slide(blank_slide_layout)
        self._add_header(slide2, "Resumen Ejecutivo de Servicio y KPIs Globales")

        # 4 Tarjetas de KPIs clave
        self._create_kpi_card(slide2, 0.8, 1.6, 2.7, 2.0, "Cumplimiento de SLA", data.get("sla_compliance", "94.2%"), "Meta comprometida: >= 90%")
        self._create_kpi_card(slide2, 3.8, 1.6, 2.7, 2.0, "Dedicación Dev (Horas)", f"{data.get('dev_hours', 145.0):.1f}h", f"{data.get('pct_dev', '68%')} del tiempo total")
        self._create_kpi_card(slide2, 6.8, 1.6, 2.7, 2.0, "Dedicación Cliente (Horas)", f"{data.get('client_hours', 68.0):.1f}h", f"{data.get('pct_client', '32%')} en feedback / revisión")
        self._create_kpi_card(slide2, 9.8, 1.6, 2.7, 2.0, "Incidencias Totales", str(data.get("incidents_count", 14)), f"{data.get('breaches_count', 1)} fuera de plazo SLA", COLOR_ACCENT)

        # Caja de texto explicativa
        desc_box = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(4.0), Inches(11.7), Inches(2.8))
        desc_box.fill.solid()
        desc_box.fill.fore_color.rgb = COLOR_BG_CARD
        desc_box.line.color.rgb = COLOR_BORDER_CARD
        dtf = desc_box.text_frame
        dtf.word_wrap = True

        dp1 = dtf.paragraphs[0]
        dp1.text = "Aspectos Más Destacados del Periodo:"
        dp1.font.bold = True
        dp1.font.size = Pt(14)
        dp1.font.color.rgb = COLOR_NAVY

        highlights = data.get("highlights", [
            "Se mantuvo el cumplimiento global de SLAs de servicio por encima del 94%, superando el objetivo pactado del 90%.",
            "La trazabilidad detallada permitió aislar 68 horas de espera en 'feedback' por validaciones de negocio del cliente.",
            "Solo se registró 1 incumplimiento menor de SLA en prioridad Media por dependencia de credenciales externas.",
            "El backlog del proyecto completó 18 entregables en el sprint con 0 defectos críticos en SQA."
        ])
        for hl in highlights:
            p = dtf.add_paragraph()
            p.text = f"• {hl}"
            p.font.size = Pt(12)
            p.font.color.rgb = COLOR_SLATE

        # ── Diapositiva 3: Segregación de Tiempos Dev vs. Cliente ──────────────
        slide3 = self.prs.slides.add_slide(blank_slide_layout)
        self._add_header(slide3, "Trazabilidad de Tiempos de Ciclo: Proveedor vs. Cliente")

        # Tabla comparativa
        rows, cols = 5, 4
        table_shape = slide3.shapes.add_table(rows, cols, Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
        tbl = table_shape.table

        headers = ["Fase del Proceso / Estado Jira", "Responsable Directo", "Horas Acumuladas", "Porcentaje sobre Ciclo Total"]
        for i, h in enumerate(headers):
            cell = tbl.cell(0, i)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_NAVY
            for p in cell.text_frame.paragraphs:
                p.font.bold = True
                p.font.size = Pt(11)
                p.font.color.rgb = COLOR_WHITE
                p.alignment = PP_ALIGN.CENTER

        state_rows = [
            ("En Análisis y Diseño de Solución", "Proveedor (Dev / BA)", f"{data.get('time_analysis', 28.5):.1f} h", "13.4%"),
            ("En Desarrollo Activo y Pruebas Unitarias", "Proveedor (Equipo Desarrollo)", f"{data.get('time_dev_active', 86.0):.1f} h", "40.3%"),
            ("Feedback y Aprobaciones de Negocio", "Cliente (Product Owner / Negocio)", f"{data.get('time_feedback', 68.0):.1f} h", "31.9%"),
            ("SQA y Pruebas de Aceptación (Release)", "Proveedor (QA) y Cliente (UAT)", f"{data.get('time_qa', 30.5):.1f} h", "14.4%"),
        ]

        for r_idx, r_data in enumerate(state_rows, start=1):
            for c_idx, val in enumerate(r_data):
                cell = tbl.cell(r_idx, c_idx)
                cell.text = val
                for p in cell.text_frame.paragraphs:
                    p.font.size = Pt(11)
                    p.font.color.rgb = COLOR_SLATE
                    if c_idx >= 2:
                        p.alignment = PP_ALIGN.CENTER

        # ── Diapositiva 4: Operaciones de Incidencias y Cumplimiento de SLAs ───
        slide4 = self.prs.slides.add_slide(blank_slide_layout)
        self._add_header(slide4, "Gestión de Incidencias y Cumplimiento de SLAs")

        rows, cols = 6, 5
        table_inc = slide4.shapes.add_table(rows, cols, Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.5))
        tbl_inc = table_inc.table

        inc_headers = ["Nivel de Prioridad", "SLA Comprometido", "Total Incidentes", "MTTR Promedio", "Tasa de Cumplimiento"]
        for i, h in enumerate(inc_headers):
            cell = tbl_inc.cell(0, i)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_NAVY
            for p in cell.text_frame.paragraphs:
                p.font.bold = True
                p.font.size = Pt(11)
                p.font.color.rgb = COLOR_WHITE
                p.alignment = PP_ALIGN.CENTER

        sla_data = [
            ("Muy Alta", "3 horas", "1", "1.8 h", "100%"),
            ("Alta", "24 horas (1 día)", "3", "12.4 h", "100%"),
            ("Media", "72 horas (3 días)", "5", "54.0 h", "80% (1 Desviación)"),
            ("Baja", "120 horas (5 días)", "3", "62.1 h", "100%"),
            ("Muy Baja", "168 horas (7 días)", "2", "88.0 h", "100%"),
        ]

        for r_idx, r_data in enumerate(sla_data, start=1):
            for c_idx, val in enumerate(r_data):
                cell = tbl_inc.cell(r_idx, c_idx)
                cell.text = val
                for p in cell.text_frame.paragraphs:
                    p.font.size = Pt(11)
                    p.font.color.rgb = COLOR_SLATE
                    p.alignment = PP_ALIGN.CENTER

        # ── Diapositiva 5: Metas y Objetivos Bilaterales (Cliente y Proveedor) ─
        slide5 = self.prs.slides.add_slide(blank_slide_layout)
        self._add_header(slide5, "Plan de Acción y Metas Bilaterales para el Próximo Mes")

        # Tarjeta Proveedor
        box_prov = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0))
        box_prov.fill.solid()
        box_prov.fill.fore_color.rgb = COLOR_BG_CARD
        box_prov.line.color.rgb = COLOR_NAVY
        tf_prov = box_prov.text_frame
        tf_prov.word_wrap = True

        p = tf_prov.paragraphs[0]
        p.text = "COMPROMISOS DEL PROVEEDOR"
        p.font.bold = True
        p.font.size = Pt(14)
        p.font.color.rgb = COLOR_NAVY

        prov_goals = [
            "Automatizar el reintento de descargas fallidas en S3 para eliminar falsas alertas operativas.",
            "Desplegar la nueva versión del conector de facturas con validación previa de esquemas.",
            "Mantener el SLA global de resolución por encima del 95% para incidencias Altas y Muy Altas.",
            "Reducir el tiempo de traspaso a SQA a menos de 4 horas tras finalizar desarrollo."
        ]
        for g in prov_goals:
            p = tf_prov.add_paragraph()
            p.text = f"✔ {g}"
            p.font.size = Pt(11)
            p.font.color.rgb = COLOR_SLATE

        # Tarjeta Cliente
        box_cli = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.6), Inches(5.0))
        box_cli.fill.solid()
        box_cli.fill.fore_color.rgb = COLOR_BG_CARD
        box_cli.line.color.rgb = COLOR_ACCENT
        tf_cli = box_cli.text_frame
        tf_cli.word_wrap = True

        p = tf_cli.paragraphs[0]
        p.text = "COMPROMISOS DEL CLIENTE"
        p.font.bold = True
        p.font.size = Pt(14)
        p.font.color.rgb = COLOR_ACCENT

        cli_goals = [
            "Designar un Product Owner delegado durante periodos de cierre para reducir tiempo en 'feedback'.",
            "Proveer las credenciales del entorno de pruebas de pasarela antes del día 5 del próximo mes.",
            "Validar las historias de usuario de analítica en un plazo máximo de 48 horas laborales.",
            "Asistir a las sesiones quirúrgicas de seguimiento con los referentes de pagos definidos en RACI."
        ]
        for g in cli_goals:
            p = tf_cli.add_paragraph()
            p.text = f"✔ {g}"
            p.font.size = Pt(11)
            p.font.color.rgb = COLOR_SLATE

        # Guardar archivo
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        self.prs.save(output_path)
        return output_path
