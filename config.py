"""
COA PDF Generator - Configuration
Adjust these settings to match your PDF template
"""

# Field positions on the PDF (x, y coordinates)
# Origin (0,0) is at bottom-left corner
# Letter size: 612 x 792 points

FIELD_POSITIONS = {
    "batch": {
        "x": 200,
        "y": 680,
        "label": "Batch"
    },
    "mfg_date": {
        "x": 200,
        "y": 660,
        "label": "Mfg Date"
    },
    "best_before": {
        "x": 200,
        "y": 640,
        "label": "Best Before"
    },
    "ffa": {
        "x": 200,
        "y": 620,
        "label": "FFA"
    },
    "peroxide": {
        "x": 200,
        "y": 600,
        "label": "Peroxide"
    },
    "slip_melting": {
        "x": 200,
        "y": 580,
        "label": "Slip Melting"
    }
}

# Font settings
FONT_NAME = "Helvetica"
FONT_SIZE = 10

# Server settings
HOST = "0.0.0.0"
PORT = 8000

# CORS settings
ALLOWED_ORIGINS = [
    "https://coa-seven-swart.vercel.app",
    "https://coa-backend.vercel.app",
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000"
]

# File settings
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = [".pdf"]
