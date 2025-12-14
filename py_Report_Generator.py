import os
from datetime import datetime
from io import BytesIO

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
import qrcode


# ================== CONFIG ==================

INPUT_CSV = "athlete_data.xlsx"
OUTPUT_DIR = "reports"

PHOTOS_DIR = "plots"      # folder containing athlete photos
PHOTO_EXT = ".jpg"         # change to ".png" if needed

# Narrower margins
MARGIN_X = 15 * mm
BOTTOM_SECTION_TOP_MM = 50  # top of the Remarks/QR section (in mm from bottom)


IMAGE_BAND_BOTTOM = 130 * mm  # bottom limit for the image band

# Metrics configuration: (Label, avg_col, best_col, ref_col)
# Metrics configuration:
# (Label, avg_col, best_col, ref_col, unit)
METRICS = [
    ("10m Speed",       "ten_m_speed_avg",  "ten_m_speed_best",  "ten_m_speed_ref",  "m/s"),
    ("Right GCT",       "right_gct_avg",    "right_gct_best",    "right_gct_ref",    "s"),
    ("Left GCT",        "left_gct_avg",     "left_gct_best",     "left_gct_ref",     "s"),
    ("Step Frequency",  "step_freq_avg",    "step_freq_best",    "step_freq_ref",    "steps/s"),
    ("Step Length",     "step_len_avg",     "step_len_best",     "step_len_ref",     "m"),
]




# ================== HELPERS ==================

def make_qr_code(data: str) -> BytesIO | None:
    """Generate QR code image in memory."""
    if not data:
        return None
    qr = qrcode.QRCode(version=1, box_size=4, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def get_athlete_plot_path(name: str) -> str | None:
    """Plots named by the athlete name, e.g. 'ABCDEF' -> plots/ABCDEF.jpg"""
    if not name:
        return None
    filename = f"{name.strip()}{PHOTO_EXT}"
    path = os.path.join(PHOTOS_DIR, filename)
    return path if os.path.isfile(path) else None


# ================== DRAW FUNCTIONS ==================

def draw_image_watermark(c: canvas.Canvas, image_path: str):
    """
    Draw a light image watermark at the TOP-CENTER of the page,
    behind all content.
    """
    width, height = A4

    if not image_path or not os.path.isfile(image_path):
        return

    img = ImageReader(image_path)
    img_w, img_h = img.getSize()
    aspect = img_h / img_w if img_w else 1.0

    # ---- Watermark size ----
    wm_width = width * 0.75          # ~35% of page width
    wm_height = wm_width * aspect

    # ---- TOP-CENTER position ----
    x = (width - wm_width) / 2.0
    y = height - wm_height - 35 * mm   # 20mm down from top edge

    # ---- Draw with transparency ----
    c.saveState()
    c.setFillAlpha(0.15)              # subtle, readable
    c.drawImage(
        img,
        x,
        y,
        width=wm_width,
        height=wm_height,
        preserveAspectRatio=True,
        mask="auto",
    )
    c.restoreState()




def draw_header_and_title(c: canvas.Canvas, date_str: str):
    """
    1) Header text (size 10)
    2) Very small gap
    3) Horizontal line
    4) Centered title
    """
    width, height = A4
    left_margin = MARGIN_X
    right_margin = MARGIN_X

    # Header text near top, small font
    y_header = height - 15 * mm
    c.setFont("Helvetica-Bold", 10)
    c.drawString(left_margin, y_header, "Deepak Singh")

    c.setFont("Helvetica", 8)
    c.drawRightString(width - right_margin, y_header, date_str)

    # Minimal distance between header and line
    line_y = y_header - 2 * mm
    c.setStrokeColor(colors.black)
    c.setLineWidth(1)
    c.line(left_margin, line_y, width - right_margin, line_y)

    # Title just below the line
    title_y = line_y - 10 * mm
    c.setFont("Helvetica-Bold", 16)
    title = "Sprint Performance Analysis Report"
    text_width = c.stringWidth(title, "Helvetica-Bold", 16)
    c.drawString((width - text_width) / 2.0, title_y, title)

def draw_athlete_info(c: canvas.Canvas, athlete_row: pd.Series):
    """
    Centered heading 'Athlete Info',
    then centered details below (outside the bar).
    """
    width, height = A4
    left_margin = MARGIN_X
    right_margin = MARGIN_X

    # Slightly below title
    y = height - 40 * mm

    # ---- Blue bar for heading ----
    label_h = 8 * mm
    bar_left = left_margin
    bar_right = width - right_margin
    bar_bottom = y - 3 * mm
    bar_width = bar_right - bar_left

    c.setFillColor(HexColor("#f77237"))
    c.setStrokeColor(HexColor("#f77237"))
    c.rect(bar_left, bar_bottom, bar_width, label_h, stroke=0, fill=1)

    # White heading text
    heading = "Athlete Info"
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.white)
    c.drawCentredString(width / 2.0, y, heading)

    # reset fill for rest
    c.setFillColor(colors.black)

    # ---- Details (same spacing as before, below heading) ----
    y -= 8 * mm

    name = str(athlete_row.get("name", "") or "")
    gender = str(athlete_row.get("gender", "") or "")
    #age = athlete_row.get("age", "")

    c.setFont("Helvetica-Bold", 14)

    line1 = f"Name: {name}"
    line2 = f"Gender: {gender}"

    c.drawCentredString(width / 2.0, y, line1)
    y -= 8 * mm
    c.drawCentredString(width / 2.0, y, line2)



def draw_metrics_table(c: canvas.Canvas, athlete_row: pd.Series) -> float:
    """
    Draw centered metrics table under Athlete Info with full grid borders
    and a centered heading 'Metrics' on a blue bar.
    All header labels and values are centered within their columns.
    """
    width, height = A4

    col_widths = [45 * mm, 35 * mm, 35 * mm, 40 * mm]
    row_height = 7 * mm
    total_width = sum(col_widths)

    # Center the table horizontally
    start_x = (width - total_width) / 2.0

    # Position of header row
    start_y = height - 72 * mm

    # ---- Heading bar "Metrics" centered above the table ----
    heading = "Metrics"
    c.setFont("Helvetica-Bold", 14)
    heading_y = start_y + 7.5 * mm

    label_h = 8 * mm
    bar_left = start_x
    bar_width = total_width
    bar_bottom = heading_y - 3 * mm

    c.setFillColor(HexColor("#f77237"))
    c.setStrokeColor(HexColor("#f77237"))
    c.rect(bar_left, bar_bottom, bar_width, label_h, stroke=0, fill=1)

    c.setFillColor(colors.white)
    c.drawCentredString(start_x + total_width / 2.0, heading_y, heading)

    c.setFillColor(colors.black)

    # Precompute column center x-coordinates
    col_centers = []
    x = start_x
    for w in col_widths:
        col_centers.append(x + w / 2.0)
        x += w

    # ---- Header row text (centered) ----
    c.setFont("Helvetica-Bold", 11)
    header_labels = ["Metric", "Avg Value", "Best Value", "Reference Value"]
    for col_center, label in zip(col_centers, header_labels):
        c.drawCentredString(col_center, start_y, label)

    # ---- Body rows text (centered in each column) ----
    c.setFont("Helvetica", 10)
    y_text = start_y - row_height

    def safe_str(v, unit: str):
        """
        Return '-' for empty values.
        For numbers, round to 2 decimal places and append unit.
        """
        if pd.isna(v):
            return "-"

        try:
            num = float(v)
            return f"{num:.2f} {unit}"
        except (ValueError, TypeError):
            s = str(v).strip()
            return "-" if s == "" else s




    for label, avg_col, best_col, ref_col, unit in METRICS:
        values = [
            label,
            safe_str(athlete_row.get(avg_col, ""), unit),
            safe_str(athlete_row.get(best_col, ""), unit),
            safe_str(athlete_row.get(ref_col, ""), unit),
        ]
        for col_center, val in zip(col_centers, values):
            c.drawCentredString(col_center, y_text, val)
        y_text -= row_height

    # ---- Full grid borders ----
    c.setStrokeColor(colors.black)
    c.setLineWidth(1)

    n_rows = len(METRICS) + 1  # header + metric rows
    top_y = start_y + (row_height * 0.6)
    bottom_y = start_y - n_rows * row_height + (row_height * 0.4)

    # Horizontal lines
    for i in range(n_rows + 1):
        y_line = top_y - i * row_height
        c.line(start_x, y_line, start_x + total_width, y_line)

    # Vertical lines
    x = start_x
    c.line(x, top_y, x, bottom_y)
    for w in col_widths:
        x += w
        c.line(x, top_y, x, bottom_y)

    # Note below table
    note_y = bottom_y - 4 * mm
    c.setFont("Helvetica-Oblique", 8)
    c.drawString(start_x, note_y, "GCT: Ground Contact Time; Reference Value: Random Values")

    return note_y - 4 * mm   # y below note



def draw_metrics_in_detail_with_plot(c: canvas.Canvas,
                                      athlete_row: pd.Series,
                                      y_bottom_of_table: float):
    """
    'Metrics in Detail' section with:
      - Box only around the image with 2mm padding
      - Original spacing to the Remarks/QR section restored
    """
    width, height = A4
    left_margin = MARGIN_X
    right_margin = MARGIN_X

    heading = "Metrics in Detail"
    label_h = 8 * mm
    padding = 2 * mm

    # Top of this section (just under the metrics table)
    y_section_top = y_bottom_of_table - 5 * mm

    # We place the box top a bit below the heading
    box_top = y_section_top - 3 * mm

    # Restore original bottom band spacing
    band_bottom = (BOTTOM_SECTION_TOP_MM + 10) * mm  # same as before

    if box_top <= band_bottom:
        return

    box_left = left_margin
    box_right = width - right_margin
    box_width = box_right - box_left
    box_bottom = band_bottom
    box_height = box_top - box_bottom

    # ---- Blue heading bar sitting on top of the box ----
    bar_bottom = box_top
    c.setFillColor(HexColor("#4889CE"))
    c.setStrokeColor(HexColor("#4889CE"))
    c.rect(box_left, bar_bottom, box_width, label_h, stroke=0, fill=1)

    # Heading text in white
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 14)
    text_y = bar_bottom + label_h / 2.0 - 3  # slight baseline tweak
    c.drawCentredString((box_left + box_right) / 2.0, text_y, heading)

    c.setFillColor(colors.black)
    c.setStrokeColor(colors.black)

    # ---- Image area inside box with 2mm padding ----
    image_top = box_top - padding
    image_bottom = box_bottom + padding

    if image_top <= image_bottom:
        # Draw border anyway
        c.setLineWidth(1)
        c.rect(box_left, box_bottom, box_width, box_height, stroke=1, fill=0)
        return

    name = str(athlete_row.get("name", "") or "")
    plot_path = get_athlete_plot_path(name)
    if plot_path:
        img_reader = ImageReader(plot_path)
        px_w, px_h = img_reader.getSize()
        aspect = px_h / px_w if px_w else 1.0

        available_w = box_width - 2 * padding
        available_h = image_top - image_bottom

        img_w = available_w
        img_h = img_w * aspect

        if img_h > available_h:
            scale = available_h / img_h
            img_w *= scale
            img_h = available_h

        x_img = box_left + padding + (available_w - img_w) / 2.0
        y_img = image_bottom + (available_h - img_h) / 2.0

        c.drawImage(
            img_reader,
            x_img,
            y_img,
            width=img_w,
            height=img_h,
            preserveAspectRatio=True,
            mask="auto",
        )

    # ---- Final border just around image area box ----
    c.setLineWidth(1)
    c.rect(box_left, box_bottom, box_width, box_height, stroke=1, fill=0)



def draw_remarks_and_qr(c: canvas.Canvas, athlete_row: pd.Series):
    """
    Two adjacent sections:
      Left: 'Remarks' + bullet points
      Right: 'Watch Your Performance' + QR code
    """
    width, height = A4
    left_margin = MARGIN_X
    right_margin = MARGIN_X
    mid_x = width / 2.0

    # Place the section safely below the image band (original spacing)
    heading_y = BOTTOM_SECTION_TOP_MM * mm

    left_center_x = (left_margin + mid_x) / 2.0
    right_center_x = (mid_x + width - right_margin) / 2.0

    label_h = 8 * mm

    # ------- Left: Remarks with blue bar -------
    bar_left_left = left_margin
    bar_right_left = mid_x - 2 * mm
    bar_width_left = bar_right_left - bar_left_left
    bar_bottom_left = heading_y - 3 * mm

    c.setFillColor(HexColor("#4889CE"))
    c.setStrokeColor(HexColor("#4889CE"))
    c.rect(bar_left_left, bar_bottom_left, bar_width_left, label_h, stroke=0, fill=1)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(left_center_x, heading_y, "Remarks")

    # Remarks content under bar
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 11)
    bullet_x = left_margin
    bullet_y = heading_y - 8 * mm
    max_width = mid_x - left_margin - 8 * mm
    bullet_prefix = "• "

    for b in [
        athlete_row.get("remark_1"),
        athlete_row.get("remark_2"),
        athlete_row.get("remark_3"),
        athlete_row.get("remark_4"),
        athlete_row.get("remark_5"),
    ]:
        if not b or (isinstance(b, float) and pd.isna(b)):
            continue
        words = str(b).split()
        line = bullet_prefix
        for w in words:
            test_line = line + w + " "
            if c.stringWidth(test_line, "Helvetica", 11) <= max_width:
                line = test_line
            else:
                c.drawString(bullet_x, bullet_y, line)
                bullet_y -= 5 * mm
                line = "  " + w + " "
        c.drawString(bullet_x, bullet_y, line)
        bullet_y -= 5 * mm

    # ------- Right: Watch Your Performance with blue bar + QR -------
    bar_left_right = mid_x + 2 * mm
    bar_right_right = width - right_margin
    bar_width_right = bar_right_right - bar_left_right
    bar_bottom_right = heading_y - 3 * mm

    c.setFillColor(HexColor("#4889CE"))
    c.setStrokeColor(HexColor("#4889CE"))
    c.rect(bar_left_right, bar_bottom_right, bar_width_right, label_h, stroke=0, fill=1)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(right_center_x, heading_y, "Watch Your Performance")

    # QR code under bar
    c.setFillColor(colors.black)
    qr_data = athlete_row.get("qr_data", "")
    qr_buf = make_qr_code(qr_data)
    if qr_buf:
        qr_img = ImageReader(qr_buf)
        qr_size = 30 * mm  # slightly smaller QR
        qr_y = heading_y - qr_size - 5 * mm
        c.drawImage(
            qr_img,
            right_center_x - qr_size / 2.0,
            qr_y,
            qr_size,
            qr_size,
            preserveAspectRatio=True,
            mask="auto",
        )



# ================== MAIN REPORT GENERATION ==================

def create_report_for_athlete(athlete_row: pd.Series, output_dir: str):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    name_raw = str(athlete_row.get("name", "Athlete") or "")
    pdf_name = name_raw.replace(" ", "_")
    filename = os.path.join(output_dir, f"{pdf_name}_report.pdf")

    c = canvas.Canvas(filename, pagesize=A4)
    
    # ---- DRAW WATERMARK FIRST ----
    draw_image_watermark(c, "logo_20251214.png")

    # Date
    date_val = athlete_row.get("date", None)
    if pd.isna(date_val) or not date_val:
        date_str = datetime.today().strftime("%d %b %Y")
    else:
        try:
            date_str = pd.to_datetime(date_val).strftime("%d %b %Y")
        except Exception:
            date_str = str(date_val)

    # 1. Header + Title (+ line between)
    draw_header_and_title(c, date_str)

    # 2. Athlete Info
    draw_athlete_info(c, athlete_row)

    # 3. Metrics Table (with borders)
    y_bottom_table = draw_metrics_table(c, athlete_row)

    # 4. Mechanical Issues + bigger image under heading
    draw_metrics_in_detail_with_plot(c, athlete_row, y_bottom_table)

    # 5. Watch Your Performance (heading) + Remarks + QR code
    draw_remarks_and_qr(c, athlete_row)

    c.showPage()
    c.save()
    print(f"Created report: {filename}")


def main():
    df = pd.read_excel(INPUT_CSV)
    # If you only want first 25:
    # df = df.head(25)
    for _, row in df.iterrows():
        create_report_for_athlete(row, OUTPUT_DIR)


if __name__ == "__main__":
    main()

