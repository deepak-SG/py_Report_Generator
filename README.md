# Sprint Performance Analysis Report Generator

A Python-based automated **PDF report generator** built using **ReportLab** for creating professional, print-ready sprint performance analysis reports for athletes.

This project reads structured athlete data from an Excel file, combines it with performance visualizations, remarks, and QR-linked media, and produces **individualized, high-quality PDF reports** with a consistent and coach-friendly layout.

---

## Features

- Automated **one-page PDF report per athlete**
- Structured **athlete information section**
- **Metrics table** with average, best, and reference values
- Values rounded to **two decimal places**
- **Metrics-in-detail** section with embedded performance plots
- **Coach remarks** with automatic text wrapping
- **QR code generation** for performance videos or dashboards
- Subtle **logo watermark** for branding
- Clean layout using a consistent color palette
- Designed using an **iterative vibe-coding workflow**

---

## Report Layout

Each generated report follows this structure:

1. **Header**
   - Analyst / Brand name  
   - Report date  
   - Divider line  
   - Report title  

2. **Athlete Info**
   - Name  
   - Gender  
   - Highlighted section header  

3. **Metrics Table**
   - 10m Speed  
   - Ground Contact Time (Right & Left)  
   - Step Frequency  
   - Step Length  
   - Average, Best, and Reference values  

4. **Metrics in Detail**
   - Large embedded performance plots  
   - Automatically scaled to page space  
   - Boxed section with section header  

5. **Bottom Section**
   - Remarks (left)  
   - QR code linking to performance media (right)  

---

## Project Structure

```
.
├── reports/
│ └── Athlete_Name_report.pdf
├── plots/
│ └── Athlete_Name.jpg
├── athlete_data.xlsx
├── logo_20251214.png
├── report_generator.py
└── README.md
```

---

## Input Data Requirements

The script expects an Excel file (`athlete_data.xlsx`) with **one row per athlete**.

### Athlete Information

| Column Name | Description |
|------------|------------|
| name | Athlete name (used for report filename and plot lookup) |
| gender | Athlete gender |
| date | Report date (optional) |

---

### Performance Metrics

Each metric requires **three columns**: average, best, and reference.

| Metric | Avg Column | Best Column | Ref Column |
|------|-----------|------------|-----------|
| 10m Speed | ten_m_speed_avg | ten_m_speed_best | ten_m_speed_ref |
| Right GCT | right_gct_avg | right_gct_best | right_gct_ref |
| Left GCT | left_gct_avg | left_gct_best | left_gct_ref |
| Step Frequency | step_freq_avg | step_freq_best | step_freq_ref |
| Step Length | step_len_avg | step_len_best | step_len_ref |

All numeric values are automatically rounded to **two decimal places** in the report.

---

### Remarks Section

Up to **five remarks** can be provided:

- remark_1  
- remark_2  
- remark_3  
- remark_4  
- remark_5  

Empty or missing remarks are automatically ignored.

---

### QR Code Data

| Column | Description |
|------|------------|
| qr_data | URL or text encoded into the QR code |

Typical use cases include:

- Sprint video link  
- Cloud-hosted performance dashboard  
- Athlete-specific analysis page  

---

## Performance Plots

- Each athlete can have a single performance plot image
- Stored inside the `plots/` directory
- Filename must match the athlete name

**Example:**

`plots/Deepak_Singh.jpg `


**Supported format:**
- `.jpg` (default, configurable)

---

## Configuration

All core settings are centralized at the top of the script:

- `INPUT_CSV = "athlete_data.xlsx"`
- `OUTPUT_DIR = "reports"`
- `PHOTOS_DIR = "plots"`
- `PHOTO_EXT = ".jpg"`

---

### Metrics Configuration

Metrics are defined declaratively using:

- Metric label  
- Average column  
- Best column  
- Reference column  
- Unit  

To add a new metric:

1. Add the required columns to the Excel file  
2. Add a new entry to the `METRICS` list  

No layout changes are required.

---

## Installation

Install the required Python packages:

`pip install pandas reportlab qrcode pillow openpyxl`

---

## Usuage 

1. Prepare `athlete_data.xlsx`
2. Add performance plots to the plots/ directory
3. Add your logo image for watermarking
4. Run the script:
    `python report_generator.py`

---

## Output

A PDF report is generated for each athlete:

`reports/Athlete_Name_report.pdf`

Each file is optimized for A4 printing and digital sharing.

---

## Assumptions and Limitations

- One page per athlete.
- One plot image per athlete.
- Input data is pre-cleaned
- Reference values are placeholders unless updated
- No multi-page overflow handling (by design)

--- 

## Author 

**Deepak Singh**

Sports Performance Analyst | Data Analyst

Built with Python, ReportLab, a performance-first mindset and lots of vibe coding.

