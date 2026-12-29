"""
Vector, selectable-text A4 Certificate of Analysis PDF generator using ReportLab.
Matches the layout, typography, table structure, stamp/signature block, and footer
of the APAG Cooking Oil "Suprem'O" Brand reference COA PDF.
"""

from __future__ import annotations

import base64
import io
import math
import os
import re
from datetime import datetime
from typing import Any, Dict, Optional
from xml.sax.saxutils import escape

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from coa_templates import get_template

PAGE_W, PAGE_H = A4  # 595.2756 x 841.8898 pt
APAG_RED = colors.HexColor("#C61D23")
APAG_DARK_RED = colors.HexColor("#A9191E")
APAG_GREY = colors.HexColor("#5C5F66")
APAG_FOOTER_BAR_GREY = colors.HexColor("#8A8D91")
APAG_TEXT_DARK = colors.HexColor("#111111")
APAG_MUTED = colors.HexColor("#4B5563")
STAMP_BLUE = colors.HexColor("#1E3A8A")
BRAND_PURPLE = colors.HexColor("#4A2F58")
BRAND_GOLD = colors.HexColor("#DFB961")
BRAND_GREEN = colors.HexColor("#226843")
BRAND_MALTA_RED = colors.HexColor("#C83E41")


# Register Calibri / Arial once so PDF gets crisp typography & Unicode glyphs
def _register_fonts() -> tuple[str, str, str, str]:
    candidates = [
        (
            "Calibri",
            r"C:\Windows\Fonts\calibri.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
            r"C:\Windows\Fonts\calibrii.ttf",
            r"C:\Windows\Fonts\calibriz.ttf",
        ),
        (
            "Arial",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\ariali.ttf",
            r"C:\Windows\Fonts\arialbi.ttf",
        ),
    ]
    registered = pdfmetrics.getRegisteredFontNames()
    for family, reg, bold, ital, bi in candidates:
        if all(os.path.exists(p) for p in (reg, bold, ital, bi)):
            f_reg = f"{family}"
            f_bold = f"{family}-Bold"
            f_ital = f"{family}-Italic"
            f_bi = f"{family}-BoldItalic"
            if f_reg not in registered:
                pdfmetrics.registerFont(TTFont(f_reg, reg))
                pdfmetrics.registerFont(TTFont(f_bold, bold))
                pdfmetrics.registerFont(TTFont(f_ital, ital))
                pdfmetrics.registerFont(TTFont(f_bi, bi))
                pdfmetrics.registerFontFamily(
                    family,
                    normal=f_reg,
                    bold=f_bold,
                    italic=f_ital,
                    boldItalic=f_bi,
                )
            return f_reg, f_bold, f_ital, f_bi

    return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique"


FONT_REG, FONT_BOLD, FONT_ITAL, FONT_BI = _register_fonts()


def _ordinal_suffix(day: int) -> str:
    if 11 <= day <= 13:
        return "th"
    return {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")


def format_date_markup(value: str) -> str:
    """Format YYYY-MM-DD as 12<sup>th</sup> Dec, 2026 (ReportLab XML markup)."""
    if not value:
        return ""
    s = value.strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", s)
    if m:
        try:
            dt = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            d = dt.day
            suf = _ordinal_suffix(d)
            month_str = dt.strftime("%b")
            return f"{d}<sup><font size='7.5'>{suf}</font></sup> {month_str}, {dt.year}"
        except ValueError:
            pass
    return escape(s)


def _format_cell_text(text: str) -> str:
    """Escape text for ReportLab Paragraph and render O₂ subscript nicely."""
    safe = escape(text or "")
    # Render Unicode subscript 2 properly in both Calibri and Helvetica fallback
    safe = safe.replace("\u2082", "<sub><font size='7'>2</font></sub>")
    return safe


def _decode_data_url(data_url: str) -> Optional[Image.Image]:
    if not data_url or not isinstance(data_url, str):
        return None
    try:
        if "," in data_url:
            _, b64 = data_url.split(",", 1)
        else:
            b64 = data_url
        raw = base64.b64decode(b64)
        img = Image.open(io.BytesIO(raw))
        img.load()
        return img
    except Exception:
        return None


def _draw_image_fit(
    c: canvas.Canvas,
    pil_img: Image.Image,
    x: float,
    y: float,
    max_w: float,
    max_h: float,
    align_v: str = "center",
    align_h: str = "left",
):
    iw, ih = pil_img.size
    if iw <= 0 or ih <= 0:
        return 0.0, 0.0
    scale = min(max_w / iw, max_h / ih)
    dw, dh = iw * scale, ih * scale

    dx = x
    if align_h == "center":
        dx = x + (max_w - dw) / 2
    elif align_h == "right":
        dx = x + (max_w - dw)

    dy = y
    if align_v == "center":
        dy = y + (max_h - dh) / 2
    elif align_v == "top":
        dy = y + (max_h - dh)

    buf = io.BytesIO()
    if pil_img.mode not in ("RGB", "RGBA"):
        pil_img = pil_img.convert("RGBA")
    pil_img.save(buf, format="PNG")
    buf.seek(0)
    c.drawImage(ImageReader(buf), dx, dy, width=dw, height=dh, mask="auto")
    return dw, dh


def _draw_apag_logo_vector(c: canvas.Canvas, x: float, y_top: float, scale: float = 1.0):
    """Draw the crisp geometric APAG™ logo (ΛPΛG) in vector paths."""
    c.saveState()
    c.translate(x, y_top)
    c.scale(scale, scale)

    c.setFillColor(APAG_RED)
    c.setStrokeColor(APAG_RED)

    # Logo baseline sits at y = -30, top at y = 0
    # First Λ (chevron A)
    p = c.beginPath()
    p.moveTo(0, -30)
    p.lineTo(13, 0)
    p.lineTo(19, 0)
    p.lineTo(32, -30)
    p.lineTo(25.2, -30)
    p.lineTo(16, -8.5)
    p.lineTo(6.8, -30)
    p.close()
    c.drawPath(p, stroke=0, fill=1)

    # P (bold rounded geometric P with flat inner stem matching letterhead)
    p2 = c.beginPath()
    p2.moveTo(35, -30)
    p2.lineTo(35, 0)
    p2.lineTo(54, 0)
    p2.curveTo(63.5, 0, 67, -5.5, 67, -11.2)
    p2.curveTo(67, -17, 63.5, -22, 54, -22)
    p2.lineTo(41.5, -22)
    p2.lineTo(41.5, -30)
    p2.close()
    c.drawPath(p2, stroke=0, fill=1)

    # Inner cutout of P
    c.setFillColor(colors.white)
    pc = c.beginPath()
    pc.moveTo(41.5, -16)
    pc.lineTo(53.2, -16)
    pc.curveTo(58.5, -16, 60.2, -13.8, 60.2, -11)
    pc.curveTo(60.2, -8.2, 58.5, -6, 53.2, -6)
    pc.lineTo(41.5, -6)
    pc.close()
    c.drawPath(pc, stroke=0, fill=1)

    # Second Λ
    c.setFillColor(APAG_RED)
    p3 = c.beginPath()
    p3.moveTo(64.5, -30)
    p3.lineTo(77.5, 0)
    p3.lineTo(83.5, 0)
    p3.lineTo(96.5, -30)
    p3.lineTo(89.7, -30)
    p3.lineTo(80.5, -8.5)
    p3.lineTo(71.3, -30)
    p3.close()
    c.drawPath(p3, stroke=0, fill=1)

    # G (stylized rounded C/G with horizontal bar matching APAG logo)
    pg = c.beginPath()
    # Outer arc from 28 deg to 332 deg, roughly centered at (114.5, -15)
    cx, cy, r_out, r_in = 114.5, -15.0, 15.5, 9.2
    c.setLineWidth(6.2)
    c.setLineCap(0)
    c.arc(cx - 12.3, cy - 12.0, cx + 12.3, cy + 12.0, startAng=40, extent=288)
    # Horizontal spur + short stem
    c.setFillColor(APAG_RED)
    c.rect(cx + 1.0, cy - 2.6, 12.2, 5.2, stroke=0, fill=1)
    c.rect(cx + 7.6, cy - 11.2, 5.6, 11.8, stroke=0, fill=1)

    # TM superscript
    c.setFont(FONT_BOLD, 6.2)
    c.setFillColor(APAG_GREY)
    c.drawString(125, -4, "TM")

    c.restoreState()


def _draw_five_point_star(c: canvas.Canvas, cx: float, cy: float, r_outer: float = 3.2, r_inner: float = 1.3):
    """Draw a crisp vector 5-point star (avoids missing Unicode glyphs in TTF fonts)."""
    p = c.beginPath()
    for i in range(10):
        ang = math.radians(90 + i * 36)
        r = r_outer if i % 2 == 0 else r_inner
        px = cx + r * math.cos(ang)
        py = cy + r * math.sin(ang)
        if i == 0:
            p.moveTo(px, py)
        else:
            p.lineTo(px, py)
    p.close()
    c.drawPath(p, stroke=0, fill=1)


ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
SIGNATURE_PNG_PATH = os.path.join(ASSETS_DIR, "signature.png")
APAG_LOGO_PNG_PATH = os.path.join(ASSETS_DIR, "apag-logo.png")


def _draw_blue_ballpoint_signature(c: canvas.Canvas, cx: float, cy: float, r: float):
    """Overlay the exact extracted blue ballpoint pen signature PNG across the stamp."""
    if not os.path.exists(SIGNATURE_PNG_PATH):
        return
    try:
        sig_img = Image.open(SIGNATURE_PNG_PATH).convert("RGBA")
        # Place signature over the center-right of the stamp with natural aspect ratio
        # Matches SVG placement: x=26..96, y=14..92 on 0..100 grid (center 50,50, radius 46)
        s = r / 46.0
        sig_w = 72.0 * s
        iw, ih = sig_img.size
        sig_h = sig_w * (ih / iw)
        x = cx + (24.0 - 50.0) * s
        # Anchor slightly below center so the two vertical strokes sit across Karachi/Pakistan
        y = cy + (50.0 - 89.0) * s
        _draw_image_fit(c, sig_img, x, y, max_w=sig_w, max_h=sig_h, align_v="bottom", align_h="left")
    except Exception:
        pass


def _draw_company_stamp_vector(
    c: canvas.Canvas,
    cx: float,
    cy: float,
    r: float = 34.0,
    company_label: str = "Agro Processors & Atmospheric Gases",
    include_signature: bool = True,
):
    """Draw a clean vector circular rubber stamp mimicking the APAG QA stamp with F/392."""
    c.saveState()
    c.setStrokeColor(STAMP_BLUE)
    c.setFillColor(STAMP_BLUE)
    c.setFillAlpha(0.88)
    c.setStrokeAlpha(0.88)

    # Outer double ring & inner ring
    c.setLineWidth(1.5)
    c.circle(cx, cy, r, stroke=1, fill=0)
    c.setLineWidth(0.7)
    c.circle(cx, cy, r - 2.4, stroke=1, fill=0)
    c.setLineWidth(0.9)
    c.circle(cx, cy, r - 11.5, stroke=1, fill=0)

    # Circular text around the arc (strip trailing 'Ltd.' so spacing matches stamp)
    cleaned_label = re.sub(r"\s*Ltd\.?\s*$", "", company_label.strip(), flags=re.IGNORECASE)
    text = (cleaned_label or "AGRO PROCESSORS & ATMOSPHERIC GASES").upper()[:38]
    if text:
        n = max(len(text), 1)
        start_deg = 225
        total_span = 270
        c.setFont(FONT_BOLD, 5.4)
        for i, ch in enumerate(text):
            ang_deg = start_deg - (i / max(n - 1, 1)) * total_span
            ang_rad = math.radians(ang_deg)
            tx = cx + (r - 7.1) * math.cos(ang_rad)
            ty = cy + (r - 7.1) * math.sin(ang_rad)
            c.saveState()
            c.translate(tx, ty)
            c.rotate(ang_deg - 90)
            c.drawCentredString(0, -1.6, ch)
            c.restoreState()

    # Center text matching uploaded stamp: F/392, / SITE. / Karachi-75700 / Pakistan
    c.setFont(FONT_BOLD, 5.8)
    c.drawCentredString(cx, cy + 8.5, "F/392,")
    c.drawCentredString(cx, cy + 2.0, "SITE.")
    c.drawCentredString(cx, cy - 4.3, "Karachi-75700")
    c.drawCentredString(cx, cy - 10.6, "Pakistan")

    # Small vector star at bottom between text ends
    _draw_five_point_star(c, cx, cy - r + 6.9, r_outer=3.3, r_inner=1.35)

    c.restoreState()

    if include_signature:
        _draw_blue_ballpoint_signature(c, cx, cy, r)


def _draw_footer_icon(c: canvas.Canvas, icon_type: str, x: float, y: float, size: float = 7.2):
    """Draw tiny crisp red contact icon (pin, phone, fax, mail)."""
    c.saveState()
    c.setStrokeColor(APAG_RED)
    c.setFillColor(APAG_RED)
    c.setLineWidth(0.55)

    # Small rounded outline box
    c.roundRect(x, y, size, size, 1.0, stroke=1, fill=0)
    cx = x + size / 2
    cy = y + size / 2

    if icon_type == "pin":
        c.circle(cx, cy + 0.8, 1.5, stroke=0, fill=1)
        p = c.beginPath()
        p.moveTo(cx - 1.4, cy + 0.3)
        p.lineTo(cx, cy - 2.3)
        p.lineTo(cx + 1.4, cy + 0.3)
        p.close()
        c.drawPath(p, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.circle(cx, cy + 0.9, 0.55, stroke=0, fill=1)
    elif icon_type == "phone":
        c.setLineWidth(0.95)
        c.setLineCap(1)
        p = c.beginPath()
        p.moveTo(cx - 1.7, cy + 1.6)
        p.curveTo(cx - 1.5, cy - 0.8, cx - 0.4, cy - 1.8, cx + 1.7, cy - 1.6)
        c.drawPath(p, stroke=1, fill=0)
        c.circle(cx - 1.6, cy + 1.5, 0.65, stroke=0, fill=1)
        c.circle(cx + 1.6, cy - 1.5, 0.65, stroke=0, fill=1)
    elif icon_type == "fax":
        c.rect(cx - 1.9, cy - 1.6, 3.8, 2.2, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.rect(cx - 1.1, cy - 0.5, 2.2, 1.4, stroke=0, fill=1)
        c.setFillColor(APAG_RED)
        c.rect(cx - 1.2, cy + 0.9, 2.4, 1.2, stroke=0, fill=1)
    elif icon_type == "mail":
        c.rect(cx - 2.1, cy - 1.4, 4.2, 2.8, stroke=1, fill=0)
        c.line(cx - 2.1, cy + 1.4, cx, cy - 0.2)
        c.line(cx + 2.1, cy + 1.4, cx, cy - 0.2)

    c.restoreState()


def _draw_footer_brand_badges(c: canvas.Canvas, x: float, y: float):
    """Draw vector Smart, Soya Supreme, and Malta footer badges."""
    c.saveState()

    # 1. Smart (purple curved rectangle)
    sx, sy = x, y + 6
    c.setFillColor(BRAND_PURPLE)
    c.roundRect(sx, sy, 36, 17, 3, stroke=0, fill=1)
    c.setFillColor(BRAND_GOLD)
    c.setFont(FONT_BI, 9.8)
    c.drawCentredString(sx + 18, sy + 5.2, "Smart")

    # 2. Soya Supreme (green diamond + ribbon)
    gx, gy = x + 46, y + 1.5
    c.setFillColor(BRAND_GREEN)
    # Horizontal subtle stripes behind diamond
    for i in range(6):
        c.rect(gx + 3, gy + 4 + i * 3.1, 26, 1.4, stroke=0, fill=1)
    p = c.beginPath()
    p.moveTo(gx + 16, gy + 26)
    p.lineTo(gx + 32, gy + 13)
    p.lineTo(gx + 16, gy)
    p.lineTo(gx, gy + 13)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    # Gold tiny ribbon top
    c.setFillColor(colors.HexColor("#DEC88B"))
    c.roundRect(gx + 6, gy + 22, 20, 5.2, 1.2, stroke=0, fill=1)
    c.setFillColor(BRAND_GREEN)
    c.setFont(FONT_BOLD, 3.0)
    c.drawCentredString(gx + 16, gy + 23.6, "SOYA SUPREME")
    c.setFillColor(BRAND_GOLD)
    c.setFont(FONT_BOLD, 5.0)
    c.drawCentredString(gx + 16, gy + 14.3, "SOYA")
    c.setFont(FONT_BOLD, 4.3)
    c.drawCentredString(gx + 16, gy + 9.2, "SUPREME")

    # 3. Malta (red oval)
    mx, my = x + 88, y + 6.2
    c.setFillColor(BRAND_MALTA_RED)
    c.ellipse(mx, my, mx + 36, my + 16.8, stroke=0, fill=1)
    c.setStrokeColor(colors.HexColor("#E7E0CF"))
    c.setLineWidth(0.6)
    c.ellipse(mx + 1.1, my + 1.0, mx + 34.9, my + 15.8, stroke=1, fill=0)
    c.setFillColor(colors.white)
    c.setFont(FONT_BOLD, 8.2)
    c.drawCentredString(mx + 18, my + 5.7, "MALTA")

    c.restoreState()


def generate_coa_pdf(payload: Dict[str, Any]) -> tuple[bytes, str]:
    """Build a crisp A4 Certificate of Analysis PDF and return (pdf_bytes, filename)."""
    template_id = payload.get("templateId") or "cooking_oil"
    template = get_template(template_id)
    defaults = template["defaults"]

    def get_str(key: str, fallback: str = "") -> str:
        val = payload.get(key)
        if val is None:
            return fallback
        return str(val).strip()

    company_name = get_str("companyName", defaults["companyName"])
    company_cert = get_str("companyCertLine", defaults["companyCertLine"])
    title = get_str("title", defaults["title"])
    product_name = get_str("productName", defaults["productName"])
    brand_name = get_str("brandName", "")
    subtitle_suffix = get_str("subtitleSuffix", "")

    coa_number = get_str("coaNumber")
    analysis_date = get_str("analysisDate")
    customer_name = get_str("customerName")
    batch_number = get_str("batchNumber")
    mfg_date = get_str("mfgDate")
    best_before = get_str("bestBefore")

    signatory_name = get_str("signatoryName", defaults["signatoryName"])
    signatory_title = get_str("signatoryTitle", defaults["signatoryTitle"])
    show_stamp = bool(payload.get("showStamp", True))
    show_footer = bool(payload.get("showFooter", True))
    show_brand_badges = bool(payload.get("showBrandBadges", True))

    custom_logo = _decode_data_url(payload.get("customLogo") or "")
    custom_stamp = _decode_data_url(payload.get("customStamp") or "")

    results: Dict[str, str] = {}
    raw_results = payload.get("results") or {}
    if isinstance(raw_results, dict):
        for k, v in raw_results.items():
            results[str(k)] = "" if v is None else str(v).strip()

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle(f"Certificate of Analysis - {batch_number or 'Draft'}")
    c.setAuthor(company_name or "APAG Laboratory")
    c.setSubject(f"{product_name} {brand_name}".strip())

    # Margins matching the printed APAG A4 letterhead
    margin_l = 42.0
    margin_r = 42.0
    content_w = PAGE_W - margin_l - margin_r  # ~511.3 pt

    # ── 1. Top-Left Logo & Company Header ────────────────────────────────────
    logo_top_y = PAGE_H - 30.0
    if custom_logo is not None:
        _draw_image_fit(
            c,
            custom_logo,
            margin_l,
            logo_top_y - 46,
            max_w=135,
            max_h=46,
            align_v="bottom",
            align_h="left",
        )
        header_text_y = logo_top_y - 54.0
    elif os.path.exists(APAG_LOGO_PNG_PATH):
        apag_logo_img = Image.open(APAG_LOGO_PNG_PATH).convert("RGBA")
        _draw_image_fit(
            c,
            apag_logo_img,
            margin_l,
            logo_top_y - 48,
            max_w=112,
            max_h=48,
            align_v="bottom",
            align_h="left",
        )
        header_text_y = logo_top_y - 56.0
    else:
        _draw_apag_logo_vector(c, margin_l, logo_top_y, scale=0.82)
        header_text_y = logo_top_y - 34.0

    if company_name:
        c.setFillColor(APAG_RED)
        c.setFont(FONT_BOLD, 7.6)
        c.drawString(margin_l, header_text_y, company_name)
        header_text_y -= 8.8
    if company_cert:
        c.setFillColor(APAG_MUTED)
        c.setFont(FONT_REG, 5.4)
        c.drawString(margin_l, header_text_y, company_cert)

    # ── 2. Centered Underlined Title & Brand Subtitle ────────────────────────
    title_y = PAGE_H - 134.0
    c.setFillColor(APAG_TEXT_DARK)
    c.setFont(FONT_BOLD, 16.5)
    title_upper = title.upper() if title else "CERTIFICATE OF ANALYSIS"
    c.drawCentredString(PAGE_W / 2, title_y, title_upper)
    tw = c.stringWidth(title_upper, FONT_BOLD, 16.5)
    c.setStrokeColor(APAG_TEXT_DARK)
    c.setLineWidth(1.25)
    c.line((PAGE_W - tw) / 2, title_y - 2.6, (PAGE_W + tw) / 2, title_y - 2.6)

    # Build dynamic subtitle: e.g. Cooking Oil “Suprem'O” Brand
    subtitle_parts = []
    if product_name:
        subtitle_parts.append(product_name)
    if brand_name:
        subtitle_parts.append(f"\u201c{brand_name}\u201d")
    if subtitle_suffix:
        subtitle_parts.append(subtitle_suffix)
    subtitle_text = " ".join(subtitle_parts).strip()

    sub_y = title_y - 25.0
    if subtitle_text:
        c.setFont(FONT_BOLD, 12.8)
        c.drawCentredString(PAGE_W / 2, sub_y, subtitle_text)
        sw = c.stringWidth(subtitle_text, FONT_BOLD, 12.8)
        c.setLineWidth(0.95)
        c.line((PAGE_W - sw) / 2, sub_y - 2.0, (PAGE_W + sw) / 2, sub_y - 2.0)

    # ── 3. Batch / Dates / Optional Metadata Block ───────────────────────────
    meta_style = ParagraphStyle(
        "meta",
        fontName=FONT_BOLD,
        fontSize=9.6,
        leading=13.5,
        textColor=APAG_TEXT_DARK,
        alignment=TA_LEFT,
    )
    left_meta_lines = []
    right_meta_lines = []

    left_meta_lines.append(f"Batch # {escape(batch_number)}")
    left_meta_lines.append(f"MFG: {format_date_markup(mfg_date)}")
    left_meta_lines.append(f"Best Before: {format_date_markup(best_before)}")

    if coa_number:
        right_meta_lines.append(f"COA # {escape(coa_number)}")
    if analysis_date:
        right_meta_lines.append(f"Date of Analysis: {format_date_markup(analysis_date)}")
    if customer_name:
        right_meta_lines.append(f"Customer: {escape(customer_name)}")

    meta_top_y = sub_y - 18.0
    # Draw left column paragraphs
    cur_y = meta_top_y
    for line in left_meta_lines:
        p = Paragraph(line, meta_style)
        _, ph = p.wrap(content_w * 0.54, 40)
        p.drawOn(c, margin_l, cur_y - ph)
        cur_y -= ph + 4.8

    # Draw optional right column metadata (only when user fills them in)
    right_y = meta_top_y
    right_style = ParagraphStyle(
        "meta_right",
        fontName=FONT_BOLD,
        fontSize=9.3,
        leading=13.0,
        textColor=APAG_TEXT_DARK,
        alignment=TA_LEFT,
    )
    for line in right_meta_lines:
        p = Paragraph(line, right_style)
        _, ph = p.wrap(content_w * 0.44, 40)
        p.drawOn(c, margin_l + content_w * 0.56, right_y - ph)
        right_y -= ph + 4.8

    table_top_y = min(cur_y, right_y) - 6.0

    # ── 4. Fixed-Structure COA Analysis Table ────────────────────────────────
    cols = template["columns"]
    col_widths = [content_w * (col["width_pct"] / 100.0) for col in cols]
    is_four_col = len(cols) == 4

    th_style = ParagraphStyle(
        "th", fontName=FONT_BOLD, fontSize=9.8, leading=11.5, alignment=TA_CENTER, textColor=APAG_TEXT_DARK
    )
    td_left = ParagraphStyle(
        "td_left", fontName=FONT_REG, fontSize=9.5, leading=11.5, alignment=TA_LEFT, textColor=APAG_TEXT_DARK
    )
    td_left_bold = ParagraphStyle(
        "td_left_bold", fontName=FONT_BOLD, fontSize=9.6, leading=11.5, alignment=TA_LEFT, textColor=APAG_TEXT_DARK
    )
    td_center = ParagraphStyle(
        "td_center", fontName=FONT_REG, fontSize=9.5, leading=11.5, alignment=TA_CENTER, textColor=APAG_TEXT_DARK
    )
    td_center_bold = ParagraphStyle(
        "td_center_bold", fontName=FONT_BOLD, fontSize=9.6, leading=11.5, alignment=TA_CENTER, textColor=APAG_TEXT_DARK
    )

    table_data = []
    style_cmds = [
        ("GRID", (0, 0), (-1, -1), 0.75, colors.HexColor("#222222")),
        ("BOX", (0, 0), (-1, -1), 0.9, colors.HexColor("#111111")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),
        ("LEFTPADDING", (0, 0), (-1, -1), 5.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5.5),
    ]

    # Header row
    table_data.append([Paragraph(escape(col["label"]), th_style) for col in cols])

    # Subtle header tint only for 3-column legacy Butter Chips template
    if not is_four_col:
        style_cmds.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D4D6D9")))
        style_cmds.append(("TOPPADDING", (0, 0), (-1, 0), 6.0))
        style_cmds.append(("BOTTOMPADDING", (0, 0), (-1, 0), 6.0))

    row_idx = 1
    for section in template["sections"]:
        if is_four_col:
            table_data.append([
                Paragraph(escape(section["code"]), td_center_bold),
                Paragraph(escape(section["title"]), td_left_bold),
                Paragraph("", td_center),
                Paragraph(escape(section.get("limitHeader", "")), td_center_bold),
            ])
        else:
            table_data.append([
                Paragraph(escape(section["title"]), td_left_bold),
                Paragraph(escape(section.get("limitHeader", "")), td_center_bold),
                Paragraph(escape(section.get("limitHeader", "")), td_center_bold),
            ])
            style_cmds.append(("BACKGROUND", (0, row_idx), (-1, row_idx), colors.HexColor("#F1F2F4")))
        row_idx += 1

        for item in section["rows"]:
            raw_val = results.get(item["key"], "")
            if item.get("fixedValue") is not None:
                resolved_val = item["fixedValue"]
            elif raw_val == "" and item.get("defaultValue") is not None:
                resolved_val = item["defaultValue"]
            else:
                resolved_val = raw_val
            val_text = _format_cell_text(resolved_val)
            label_text = _format_cell_text(item["label"])
            limit_text = _format_cell_text(item.get("limit", ""))
            if is_four_col:
                table_data.append([
                    Paragraph(escape(item["sn"]), td_center),
                    Paragraph(label_text, td_left),
                    Paragraph(val_text, td_center),
                    Paragraph(limit_text, td_center),
                ])
            else:
                table_data.append([
                    Paragraph(label_text, td_left),
                    Paragraph(val_text, td_center),
                    Paragraph(limit_text, td_center),
                ])
            row_idx += 1

    # Consistent compact row heights matching reference PDF
    tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle(style_cmds))
    _, tbl_h = tbl.wrap(content_w, PAGE_H)
    tbl_y = table_top_y - tbl_h
    tbl.drawOn(c, margin_l, tbl_y)

    # ── 5. Stamp & Signature Block ───────────────────────────────────────────
    sig_block_top = tbl_y - 26.0
    if show_stamp:
        if custom_stamp is not None:
            _draw_image_fit(
                c,
                custom_stamp,
                margin_l - 4,
                sig_block_top - 78,
                max_w=110,
                max_h=78,
                align_v="bottom",
                align_h="left",
            )
        else:
            _draw_company_stamp_vector(
                c,
                cx=margin_l + 42,
                cy=sig_block_top - 40,
                r=34.0,
                company_label=company_name or "Agro Processors & Atmospheric Gases Ltd.",
            )

    sig_name_y = sig_block_top - 94.0
    if signatory_name:
        c.setFillColor(APAG_TEXT_DARK)
        c.setFont(FONT_REG, 9.8)
        c.drawString(margin_l, sig_name_y, signatory_name)
    if signatory_title:
        c.setFillColor(APAG_TEXT_DARK)
        c.setFont(FONT_REG, 9.5)
        c.drawString(margin_l, sig_name_y - 17.5, signatory_title)

    # ── 6. APAG Letterhead Footer ────────────────────────────────────────────
    if show_footer:
        # Bottom diagonal banner (height ~22 pt)
        bar_h = 22.0
        # Grey slanted left strip
        c.saveState()
        c.setFillColor(APAG_FOOTER_BAR_GREY)
        p_grey = c.beginPath()
        p_grey.moveTo(0, 0)
        p_grey.lineTo(PAGE_W * 0.54, 0)
        p_grey.lineTo(PAGE_W * 0.57, bar_h)
        p_grey.lineTo(0, bar_h)
        p_grey.close()
        c.drawPath(p_grey, stroke=0, fill=1)

        # Red slanted right strip
        c.setFillColor(APAG_RED)
        p_red = c.beginPath()
        p_red.moveTo(PAGE_W * 0.558, 0)
        p_red.lineTo(PAGE_W, 0)
        p_red.lineTo(PAGE_W, bar_h)
        p_red.lineTo(PAGE_W * 0.588, bar_h)
        p_red.close()
        c.drawPath(p_red, stroke=0, fill=1)

        website = get_str("website", defaults["website"])
        if website:
            c.setFillColor(colors.white)
            c.setFont(FONT_BOLD, 8.2)
            c.drawRightString(PAGE_W - margin_r, 7.6, website)
        c.restoreState()

        # Office columns & brand badges above bottom bar
        fy_top = 86.0
        line_gap = 9.2
        col1_x = margin_l - 8
        col2_x = margin_l + 170

        # Column 1: Registered Office & Factory
        o1_title = get_str("office1Title", defaults["office1Title"])
        o1_l1 = get_str("office1Line1", defaults["office1Line1"])
        o1_phone = get_str("office1Phone", defaults["office1Phone"])
        o1_fax = get_str("office1Fax", defaults["office1Fax"])
        o1_email = get_str("office1Email", defaults["office1Email"])

        y1 = fy_top
        if o1_title:
            _draw_footer_icon(c, "pin", col1_x, y1 - 1.2)
            c.setFillColor(APAG_TEXT_DARK)
            c.setFont(FONT_BOLD, 6.8)
            c.drawString(col1_x + 10.5, y1, o1_title)
            y1 -= line_gap
        if o1_l1:
            c.setFillColor(APAG_MUTED)
            c.setFont(FONT_REG, 6.4)
            c.drawString(col1_x, y1, o1_l1)
            y1 -= line_gap
        if o1_phone:
            _draw_footer_icon(c, "phone", col1_x, y1 - 1.2)
            c.setFillColor(APAG_MUTED)
            c.setFont(FONT_REG, 6.3)
            c.drawString(col1_x + 10.5, y1, o1_phone)
            y1 -= line_gap
        if o1_fax:
            _draw_footer_icon(c, "fax", col1_x, y1 - 1.2)
            c.setFillColor(APAG_MUTED)
            c.setFont(FONT_REG, 6.3)
            c.drawString(col1_x + 10.5, y1, o1_fax)
            y1 -= line_gap
        if o1_email:
            _draw_footer_icon(c, "mail", col1_x, y1 - 1.2)
            c.setFillColor(APAG_MUTED)
            c.setFont(FONT_REG, 6.3)
            c.drawString(col1_x + 10.5, y1, o1_email)

        # Column 2: Sales & Marketing Office
        o2_title = get_str("office2Title", defaults["office2Title"])
        o2_l1 = get_str("office2Line1", defaults["office2Line1"])
        o2_l2 = get_str("office2Line2", defaults["office2Line2"])
        o2_phone = get_str("office2Phone", defaults["office2Phone"])
        o2_fax = get_str("office2Fax", defaults["office2Fax"])

        y2 = fy_top
        if o2_title:
            _draw_footer_icon(c, "pin", col2_x, y2 - 1.2)
            c.setFillColor(APAG_TEXT_DARK)
            c.setFont(FONT_BOLD, 6.8)
            c.drawString(col2_x + 10.5, y2, o2_title)
            y2 -= line_gap
        if o2_l1:
            c.setFillColor(APAG_MUTED)
            c.setFont(FONT_REG, 6.4)
            c.drawString(col2_x, y2, o2_l1)
            y2 -= line_gap
        if o2_l2:
            c.setFillColor(APAG_MUTED)
            c.setFont(FONT_REG, 6.4)
            c.drawString(col2_x, y2, o2_l2)
            y2 -= line_gap
        if o2_phone:
            _draw_footer_icon(c, "phone", col2_x, y2 - 1.2)
            c.setFillColor(APAG_MUTED)
            c.setFont(FONT_REG, 6.3)
            c.drawString(col2_x + 10.5, y2, o2_phone)
            y2 -= line_gap
        if o2_fax:
            _draw_footer_icon(c, "fax", col2_x, y2 - 1.2)
            c.setFillColor(APAG_MUTED)
            c.setFont(FONT_REG, 6.3)
            c.drawString(col2_x + 10.5, y2, o2_fax)

        # Column 3: Brand Badges
        if show_brand_badges:
            _draw_footer_brand_badges(c, PAGE_W - margin_r - 122, 46.0)

    c.showPage()
    c.save()

    # Build clean filename: COA_BatchNumber_Date.pdf
    safe_batch = re.sub(r"[^A-Za-z0-9_-]+", "-", batch_number).strip("-") or "DRAFT"
    date_token = analysis_date or mfg_date or datetime.now().strftime("%Y-%m-%d")
    safe_date = re.sub(r"[^A-Za-z0-9_-]+", "-", date_token).strip("-")
    filename = f"COA_{safe_batch}_{safe_date}.pdf"

    return buf.getvalue(), filename
