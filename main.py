from typing import Any, Dict, Optional

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import os
import shutil
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from PyPDF2 import PdfReader, PdfWriter
import io

from coa_templates import TEMPLATES
from pdf_generator import generate_coa_pdf

# Import configuration
try:
    from config import FIELD_POSITIONS, FONT_NAME, FONT_SIZE, ALLOWED_ORIGINS
except ImportError:
    FIELD_POSITIONS = {
        "batch": {"x": 200, "y": 680, "label": "Batch"},
        "mfg_date": {"x": 200, "y": 660, "label": "Mfg Date"},
        "best_before": {"x": 200, "y": 640, "label": "Best Before"},
        "ffa": {"x": 200, "y": 620, "label": "FFA"},
        "peroxide": {"x": 200, "y": 600, "label": "Peroxide"},
        "slip_melting": {"x": 200, "y": 580, "label": "Slip Melting"},
    }
    FONT_NAME = "Helvetica"
    FONT_SIZE = 10
    ALLOWED_ORIGINS = [
        "https://coa-seven-swart.vercel.app",
        "https://coa-backend.vercel.app",
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]

# Allow optional comma-separated origins from environment
ENV_ORIGINS = [
    o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()
]
if ENV_ORIGINS:
    ALLOWED_ORIGINS = list(dict.fromkeys([*ALLOWED_ORIGINS, *ENV_ORIGINS]))

app = FastAPI(title="APAG COA PDF Generator API", version="2.0.0")

# CORS middleware (expose Content-Disposition so browsers can read filename)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

# Read-only filesystem safe paths (Vercel allows writes only under /tmp)
BASE_WRITE_DIR = "/tmp" if os.getenv("VERCEL") else os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_WRITE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_WRITE_DIR, "outputs")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

TEMPLATE_PATH = None


class CoaPdfRequest(BaseModel):
    templateId: str = "cooking_oil"
    companyName: Optional[str] = None
    companyCertLine: Optional[str] = None
    title: Optional[str] = None
    productName: Optional[str] = None
    brandName: Optional[str] = ""
    subtitleSuffix: Optional[str] = ""
    coaNumber: Optional[str] = ""
    analysisDate: Optional[str] = ""
    customerName: Optional[str] = ""
    batchNumber: str = Field(..., min_length=1, description="Batch number is required")
    mfgDate: str = Field(..., min_length=1, description="Manufacturing date is required")
    bestBefore: str = Field(..., min_length=1, description="Best before / expiry date is required")
    results: Dict[str, Any] = Field(default_factory=dict)
    signatoryName: Optional[str] = None
    signatoryTitle: Optional[str] = None
    showStamp: bool = True
    showFooter: bool = True
    showBrandBadges: bool = True
    customLogo: Optional[str] = None
    customStamp: Optional[str] = None
    office1Title: Optional[str] = None
    office1Line1: Optional[str] = None
    office1Phone: Optional[str] = None
    office1Fax: Optional[str] = None
    office1Email: Optional[str] = None
    office2Title: Optional[str] = None
    office2Line1: Optional[str] = None
    office2Line2: Optional[str] = None
    office2Phone: Optional[str] = None
    office2Fax: Optional[str] = None
    website: Optional[str] = None


@app.get("/")
async def root():
    return {
        "message": "APAG COA PDF Generator API",
        "version": "2.0.0",
        "endpoints": {
            "templates": "GET /api/templates",
            "generate_coa_pdf": "POST /api/generate-coa-pdf",
            "health": "GET /health",
            "legacy_upload_template": "POST /upload-template",
            "legacy_generate_pdf": "POST /generate-pdf",
        },
    }


@app.get("/api/templates")
async def list_templates():
    """Return fixed COA template definitions."""
    return {"templates": TEMPLATES}


@app.post("/api/generate-coa-pdf")
async def generate_coa_pdf_endpoint(payload: CoaPdfRequest):
    """Generate a selectable-text, vector A4 Certificate of Analysis PDF."""
    try:
        if payload.templateId not in TEMPLATES:
            raise HTTPException(status_code=400, detail=f"Unknown templateId: {payload.templateId}")

        pdf_bytes, filename = generate_coa_pdf(payload.model_dump())

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Cache-Control": "no-store",
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating COA PDF: {str(e)}")


@app.post("/upload-template")
async def upload_template(file: UploadFile = File(...)):
    """Legacy endpoint: upload a PDF template file."""
    global TEMPLATE_PATH
    try:
        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")

        file_path = os.path.join(UPLOAD_DIR, os.path.basename(file.filename))
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        TEMPLATE_PATH = file_path
        return {
            "message": "Template uploaded successfully",
            "filename": os.path.basename(file.filename),
            "path": file_path,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading template: {str(e)}")


@app.post("/generate-pdf")
async def generate_pdf(
    batch: str = Form(...),
    mfg_date: str = Form(...),
    best_before: str = Form(...),
    ffa: str = Form(...),
    peroxide: str = Form(...),
    slip_melting: str = Form(...),
):
    """Legacy endpoint: overlay form data onto an uploaded PDF template."""
    try:
        if not TEMPLATE_PATH or not os.path.exists(TEMPLATE_PATH):
            raise HTTPException(status_code=400, detail="No template uploaded. Please upload a template first.")

        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize=A4)
        can.setFont(FONT_NAME, FONT_SIZE)

        field_data = {
            "batch": batch,
            "mfg_date": mfg_date,
            "best_before": best_before,
            "ffa": ffa,
            "peroxide": peroxide,
            "slip_melting": slip_melting,
        }

        for field_name, value in field_data.items():
            if field_name in FIELD_POSITIONS:
                pos = FIELD_POSITIONS[field_name]
                label = pos.get("label", field_name)
                can.drawString(pos["x"], pos["y"], f"{label}: {value}")

        can.save()
        packet.seek(0)

        template_pdf = PdfReader(TEMPLATE_PATH)
        overlay_pdf = PdfReader(packet)
        output = PdfWriter()

        page = template_pdf.pages[0]
        page.merge_page(overlay_pdf.pages[0])
        output.add_page(page)

        for i in range(1, len(template_pdf.pages)):
            output.add_page(template_pdf.pages[i])

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"COA_{batch.replace(' ', '_')}_{timestamp}.pdf"
        output_path = os.path.join(OUTPUT_DIR, output_filename)

        with open(output_path, "wb") as output_file:
            output.write(output_file)

        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename=output_filename,
            headers={"Content-Disposition": f'attachment; filename="{output_filename}"'},
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating PDF: {str(e)}")


@app.get("/health")
@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "templates": list(TEMPLATES.keys()),
        "template_uploaded": TEMPLATE_PATH is not None,
        "template_path": TEMPLATE_PATH if TEMPLATE_PATH else None,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
