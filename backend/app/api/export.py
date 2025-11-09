"""Export endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pathlib import Path

from ..database import get_db
from ..models.backtest import BacktestReport

router = APIRouter()


@router.get("/{report_id}.pdf")
async def export_pdf(report_id: int, db: Session = Depends(get_db)):
    """Export backtest report as PDF."""
    report = db.query(BacktestReport).filter(BacktestReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if not report.report_pdf_path or not Path(report.report_pdf_path).exists():
        raise HTTPException(status_code=404, detail="PDF report not found")

    return FileResponse(
        path=report.report_pdf_path,
        media_type="application/pdf",
        filename=f"backtest_report_{report_id}.pdf",
    )


@router.get("/{report_id}.xlsx")
async def export_excel(report_id: int, db: Session = Depends(get_db)):
    """Export backtest report as Excel."""
    report = db.query(BacktestReport).filter(BacktestReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if not report.report_excel_path or not Path(report.report_excel_path).exists():
        raise HTTPException(status_code=404, detail="Excel report not found")

    return FileResponse(
        path=report.report_excel_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=f"backtest_report_{report_id}.xlsx",
    )
