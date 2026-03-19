import io
import base64
from datetime import datetime
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


# ── Color Palette ─────────────────────────────────────────────
DARK_BG     = colors.HexColor("#0a0a0f")
ACCENT      = colors.HexColor("#00e5ff")
ACCENT2     = colors.HexColor("#ff6b35")
SUCCESS     = colors.HexColor("#00ff88")
WARNING     = colors.HexColor("#ffaa00")
DANGER      = colors.HexColor("#ff4444")
LIGHT_GRAY  = colors.HexColor("#f5f5f5")
MID_GRAY    = colors.HexColor("#cccccc")
DARK_GRAY   = colors.HexColor("#333333")
WHITE       = colors.white
BLACK       = colors.black


def get_risk_color(risk_level: str):
    if "CRITICAL" in risk_level: return DANGER
    if "HIGH"     in risk_level: return WARNING
    if "MEDIUM"   in risk_level: return colors.orange
    return SUCCESS


def generate_fmea_pdf(
    cad_result:       dict = None,
    surrogate_result: dict = None,
    pinn_result:      dict = None,
    fmea_result:      dict = None,
    component_name:   str  = "Component",
    engineer_name:    str  = "QuantaMech AI",
) -> bytes:
    """
    Generate a professional PDF report combining all module results.
    Returns PDF as bytes.
    """
    buffer = io.BytesIO()
    doc    = SimpleDocTemplate(
        buffer,
        pagesize     = A4,
        rightMargin  = 20*mm,
        leftMargin   = 20*mm,
        topMargin    = 20*mm,
        bottomMargin = 20*mm
    )

    styles  = getSampleStyleSheet()
    story   = []

    # ── Custom Styles ─────────────────────────────────────────
    title_style = ParagraphStyle(
        "CustomTitle",
        parent    = styles["Title"],
        fontSize  = 24,
        textColor = DARK_GRAY,
        spaceAfter= 6,
        alignment = TA_CENTER,
        fontName  = "Helvetica-Bold"
    )
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent    = styles["Normal"],
        fontSize  = 11,
        textColor = colors.HexColor("#666666"),
        alignment = TA_CENTER,
        spaceAfter= 4
    )
    section_style = ParagraphStyle(
        "Section",
        parent    = styles["Heading1"],
        fontSize  = 13,
        textColor = WHITE,
        backColor = DARK_GRAY,
        spaceBefore= 12,
        spaceAfter = 8,
        leftIndent = 8,
        fontName  = "Helvetica-Bold"
    )
    subsection_style = ParagraphStyle(
        "Subsection",
        parent    = styles["Heading2"],
        fontSize  = 11,
        textColor = DARK_GRAY,
        spaceBefore= 8,
        spaceAfter = 4,
        fontName  = "Helvetica-Bold"
    )
    body_style = ParagraphStyle(
        "Body",
        parent    = styles["Normal"],
        fontSize  = 9,
        textColor = DARK_GRAY,
        spaceAfter= 4,
        leading   = 14
    )
    alert_style = ParagraphStyle(
        "Alert",
        parent    = styles["Normal"],
        fontSize  = 10,
        textColor = WHITE,
        backColor = DANGER,
        spaceBefore= 6,
        spaceAfter = 6,
        leftIndent = 8,
        rightIndent= 8,
        leading   = 16
    )

    # ══════════════════════════════════════════════════════════
    # HEADER
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph("⚙ QuantaMech", title_style))
    story.append(Paragraph(
    "AI-Powered Mechanical Engineering Analysis Report",
    subtitle_style
    ))
    story.append(Paragraph(
    "Founded by NEEL MONDAL — Jadavpur University",
    ParagraphStyle(
        "Founder",
        parent    = styles["Normal"],
        fontSize  = 10,
        textColor = ACCENT,
        alignment = TA_CENTER,
        spaceAfter= 8,
        fontName  = "Helvetica-BoldOblique"
        )
    ))
    story.append(HRFlowable(
    width="100%", thickness=2,
    color=ACCENT, spaceAfter=8
    ))

    # Report metadata table
    now = datetime.now().strftime("%d %B %Y, %H:%M")
    meta_data = [
        ["Component:", component_name,
         "Date:", now],
        ["Engineer:", engineer_name,
         "Report ID:", f"IM-{datetime.now().strftime('%Y%m%d%H%M')}"],
        ["Platform:", "QuantaMech v1.0",
         "Status:", "✅ Analysis Complete"]
    ]
    meta_table = Table(meta_data, colWidths=[35*mm, 65*mm, 25*mm, 45*mm])
    meta_table.setStyle(TableStyle([
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("FONTNAME",    (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTNAME",    (2,0), (2,-1), "Helvetica-Bold"),
        ("TEXTCOLOR",   (0,0), (0,-1), DARK_GRAY),
        ("BACKGROUND",  (0,0), (-1,-1), LIGHT_GRAY),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [LIGHT_GRAY, WHITE]),
        ("GRID",        (0,0), (-1,-1), 0.5, MID_GRAY),
        ("PADDING",     (0,0), (-1,-1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # ══════════════════════════════════════════════════════════
    # EXECUTIVE SUMMARY
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph("EXECUTIVE SUMMARY", section_style))

    if fmea_result:
        summary = fmea_result.get("summary", {})
        risk    = summary.get("overall_risk", "Unknown")
        rpn     = summary.get("highest_rpn", 0)
        assess  = fmea_result.get("overall_assessment", "")

        risk_color = get_risk_color(risk)

        summary_data = [
            ["Overall Risk Level", "Highest RPN",
             "Critical Items", "Failure Modes"],
            [risk, str(rpn),
             str(summary.get("critical_items", 0)),
             str(summary.get("total_failure_modes", 0))]
        ]
        sum_table = Table(
            summary_data,
            colWidths=[45*mm, 35*mm, 35*mm, 35*mm]
        )
        sum_table.setStyle(TableStyle([
            ("BACKGROUND",  (0,0), (-1,0), DARK_GRAY),
            ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
            ("BACKGROUND",  (0,1), (0,1), risk_color),
            ("TEXTCOLOR",   (0,1), (0,1), WHITE),
            ("BACKGROUND",  (1,1), (-1,1), LIGHT_GRAY),
            ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTNAME",    (0,1), (-1,1), "Helvetica-Bold"),
            ("FONTSIZE",    (0,0), (-1,-1), 10),
            ("ALIGN",       (0,0), (-1,-1), "CENTER"),
            ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
            ("GRID",        (0,0), (-1,-1), 0.5, MID_GRAY),
            ("PADDING",     (0,0), (-1,-1), 8),
            ("ROWHEIGHT",   (0,0), (-1,-1), 14),
        ]))
        story.append(sum_table)
        story.append(Spacer(1, 6))

        if assess:
            story.append(Paragraph(assess, body_style))

    # ══════════════════════════════════════════════════════════
    # MODULE 4 — CAD FEATURES
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph("MODULE 4 — CAD FEATURE ANALYSIS", section_style))

    if cad_result:
        bbox  = cad_result.get("bounding_box", {})
        mesh  = cad_result.get("mesh_stats", {})
        mass  = cad_result.get("mass_properties", {})
        feats = cad_result.get("detected_features", {})
        qual  = cad_result.get("design_quality", {})

        cad_data = [
            ["Property", "Value", "Property", "Value"],
            ["Length",   f"{bbox.get('length', 'N/A')} mm",
             "Width",    f"{bbox.get('width', 'N/A')} mm"],
            ["Height",   f"{bbox.get('height', 'N/A')} mm",
             "Volume",   f"{mass.get('volume_mm3', 'N/A')} mm³"],
            ["Mass",     f"{mass.get('mass_kg', 'N/A')} kg",
             "Density",  f"{mass.get('density_kg_m3', 7850)} kg/m³"],
            ["Vertices", str(mesh.get('vertex_count', 'N/A')),
             "Faces",    str(mesh.get('face_count', 'N/A'))],
            ["Watertight", "✅ Yes" if mesh.get('is_watertight') else "❌ No",
             "Shape",    cad_result.get('shape_classification', 'N/A')],
            ["Holes",    str(feats.get('holes_detected', 0)),
             "Quality",  f"{qual.get('grade', 'N/A')} ({qual.get('score', 0)}/100)"],
        ]
        cad_table = Table(cad_data, colWidths=[40*mm, 45*mm, 40*mm, 45*mm])
        cad_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,0), DARK_GRAY),
            ("TEXTCOLOR",     (0,0), (-1,0), WHITE),
            ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTNAME",      (0,1), (0,-1), "Helvetica-Bold"),
            ("FONTNAME",      (2,1), (2,-1), "Helvetica-Bold"),
            ("FONTSIZE",      (0,0), (-1,-1), 9),
            ("ROWBACKGROUNDS",(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
            ("GRID",          (0,0), (-1,-1), 0.5, MID_GRAY),
            ("PADDING",       (0,0), (-1,-1), 6),
        ]))
        story.append(cad_table)

        # Quality issues
        if qual.get("issues"):
            story.append(Spacer(1, 6))
            story.append(Paragraph(
                "⚠️ Design Issues Detected:", subsection_style
            ))
            for issue in qual["issues"]:
                story.append(Paragraph(f"• {issue}", body_style))

    # ══════════════════════════════════════════════════════════
    # MODULE 5 — SURROGATE MODEL
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph(
        "MODULE 5 — STRUCTURAL ANALYSIS (SURROGATE MODEL)",
        section_style
    ))

    if surrogate_result:
        preds = surrogate_result.get("predictions", {})

        sf    = preds.get("safety_factor", 0)
        sf_color = SUCCESS if sf >= 2 else (WARNING if sf >= 1.2 else DANGER)

        struct_data = [
            ["Parameter", "Value", "Unit", "Assessment"],
            ["Max Stress",
             str(preds.get("max_stress", "N/A")),
             "MPa",
             preds.get("stress_assessment", "N/A")],
            ["Max Deformation",
             str(preds.get("deformation", "N/A")),
             "mm", "—"],
            ["Safety Factor",
             str(preds.get("safety_factor", "N/A")),
             "—",
             preds.get("safety_assessment", "N/A")],
            ["Natural Frequency",
             str(preds.get("nat_frequency", "N/A")),
             "Hz", "—"],
        ]
        struct_table = Table(
            struct_data,
            colWidths=[50*mm, 35*mm, 20*mm, 65*mm]
        )
        struct_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,0), DARK_GRAY),
            ("TEXTCOLOR",     (0,0), (-1,0), WHITE),
            ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE",      (0,0), (-1,-1), 9),
            ("ROWBACKGROUNDS",(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
            ("GRID",          (0,0), (-1,-1), 0.5, MID_GRAY),
            ("PADDING",       (0,0), (-1,-1), 6),
            ("BACKGROUND",    (0,3), (-1,3), sf_color),
            ("TEXTCOLOR",     (0,3), (-1,3), WHITE),
        ]))
        story.append(struct_table)

    # ══════════════════════════════════════════════════════════
    # MODULE 1 — FMEA TABLE
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph("MODULE 1 — FMEA ANALYSIS TABLE", section_style))

    if fmea_result:
        fmea_table_data = [[
            "Failure Mode", "S", "O", "D", "RPN", "Risk Level"
        ]]
        for item in fmea_result.get("fmea_table", []):
            fmea_table_data.append([
                item["failure_mode"],
                str(item["severity"]),
                str(item["occurrence"]),
                str(item["detection"]),
                str(item["rpn"]),
                item["risk_level"]
            ])

        fmea_tbl = Table(
            fmea_table_data,
            colWidths=[60*mm, 12*mm, 12*mm, 12*mm, 15*mm, 59*mm]
        )

        fmea_style = [
            ("BACKGROUND",  (0,0), (-1,0), DARK_GRAY),
            ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
            ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE",    (0,0), (-1,-1), 9),
            ("ALIGN",       (1,0), (4,-1), "CENTER"),
            ("GRID",        (0,0), (-1,-1), 0.5, MID_GRAY),
            ("PADDING",     (0,0), (-1,-1), 6),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ]

        # Color RPN cells by risk
        for i, item in enumerate(fmea_result.get("fmea_table", []), 1):
            rpn   = item["rpn"]
            color = (DANGER  if rpn >= 200 else
                     WARNING if rpn >= 120 else
                     colors.orange if rpn >= 60 else
                     SUCCESS)
            fmea_style.append(("BACKGROUND", (4,i), (4,i), color))
            fmea_style.append(("TEXTCOLOR",  (4,i), (4,i), WHITE))

        fmea_tbl.setStyle(TableStyle(fmea_style))
        story.append(fmea_tbl)

        # RPN Legend
        story.append(Spacer(1, 4))
        legend_data = [[
            "🟢 LOW (< 60)",
            "🟡 MEDIUM (60-119)",
            "🟠 HIGH (120-199)",
            "🔴 CRITICAL (≥ 200)"
        ]]
        legend = Table(legend_data, colWidths=[42*mm]*4)
        legend.setStyle(TableStyle([
            ("FONTSIZE",  (0,0), (-1,-1), 8),
            ("ALIGN",     (0,0), (-1,-1), "CENTER"),
            ("BACKGROUND",(0,0), (0,0), SUCCESS),
            ("BACKGROUND",(1,0), (1,0), colors.yellow),
            ("BACKGROUND",(2,0), (2,0), WARNING),
            ("BACKGROUND",(3,0), (3,0), DANGER),
            ("TEXTCOLOR", (0,0), (0,0), WHITE),
            ("TEXTCOLOR", (3,0), (3,0), WHITE),
            ("PADDING",   (0,0), (-1,-1), 4),
            ("GRID",      (0,0), (-1,-1), 0.5, MID_GRAY),
        ]))
        story.append(legend)

    # ══════════════════════════════════════════════════════════
    # RECOMMENDATIONS
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph("RECOMMENDATIONS", section_style))

    if fmea_result:
        all_recs = []
        for item in fmea_result.get("fmea_table", []):
            for rec in item.get("recommendations", [])[:2]:
                if rec not in all_recs:
                    all_recs.append(rec)

        for i, rec in enumerate(all_recs[:8], 1):
            story.append(Paragraph(
                f"{i}. {rec}", body_style
            ))

    # ══════════════════════════════════════════════════════════
    # FOOTER
    # ══════════════════════════════════════════════════════════
    story.append(Spacer(1, 10))
    story.append(HRFlowable(
        width="100%", thickness=1,
        color=MID_GRAY, spaceAfter=6
    ))
    story.append(Paragraph(
        f"Generated by QuantaMech AI Platform v1.0 | "
        f"{datetime.now().strftime('%d %B %Y')} | "
        f"This report is AI-generated and should be verified by a qualified engineer.",
        ParagraphStyle(
            "Footer",
            parent    = styles["Normal"],
            fontSize  = 7,
            textColor = colors.HexColor("#999999"),
            alignment = TA_CENTER
        )
    ))

    doc.build(story)
    return buffer.getvalue()


def generate_pdf_base64(
    cad_result:       dict = None,
    surrogate_result: dict = None,
    pinn_result:      dict = None,
    fmea_result:      dict = None,
    component_name:   str  = "Component"
) -> str:
    """Generate PDF and return as base64 string."""
    pdf_bytes = generate_fmea_pdf(
        cad_result       = cad_result,
        surrogate_result = surrogate_result,
        pinn_result      = pinn_result,
        fmea_result      = fmea_result,
        component_name   = component_name
    )
    return base64.b64encode(pdf_bytes).decode("utf-8")