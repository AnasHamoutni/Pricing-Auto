"""Backtesting endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from ..database import get_db
from ..models.backtest import BacktestReport
from ..models.tariff import TariffTable
from ..schemas.backtest import BacktestRequest, BacktestResponse
from ..services.backtest import BacktestService

router = APIRouter()


@router.post("/run", response_model=BacktestResponse)
async def run_backtest(
    backtest_config: BacktestRequest,
    db: Session = Depends(get_db),
):
    """
    Run backtest analysis.

    Compares actual historical performance vs. what the new tariff would have produced.
    """
    # Verify tariff table exists
    tariff = (
        db.query(TariffTable).filter(TariffTable.id == backtest_config.tariff_table_id).first()
    )
    if not tariff:
        raise HTTPException(status_code=404, detail="Tariff table not found")

    backtest_service = BacktestService()
    try:
        result = backtest_service.run_backtest(
            tariff_table_path=tariff.table_path,
            historical_data_path=backtest_config.historical_data_path,
            start_date=backtest_config.start_date,
            end_date=backtest_config.end_date,
            segments=backtest_config.segments,
        )

        # Create backtest report
        report = BacktestReport(
            name=backtest_config.name or f"Backtest_{tariff.id}",
            description=backtest_config.description,
            tariff_table_id=tariff.id,
            start_date=backtest_config.start_date,
            end_date=backtest_config.end_date,
            total_premium_before=result["summary"]["total_premium_before"],
            total_premium_after=result["summary"]["total_premium_after"],
            total_claims=result["summary"]["total_claims"],
            loss_ratio_before=result["summary"]["loss_ratio_before"],
            loss_ratio_after=result["summary"]["loss_ratio_after"],
            profit_before=result["summary"]["profit_before"],
            profit_after=result["summary"]["profit_after"],
            by_segment=result["by_segment"],
            report_pdf_path=result.get("pdf_path"),
            report_excel_path=result.get("excel_path"),
            detailed_data_path=result.get("detailed_path"),
        )
        db.add(report)
        db.commit()
        db.refresh(report)

        return report

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running backtest: {str(e)}")


@router.get("/reports")
async def list_backtest_reports(
    tariff_table_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List all backtest reports."""
    query = db.query(BacktestReport)

    if tariff_table_id:
        query = query.filter(BacktestReport.tariff_table_id == tariff_table_id)

    total = query.count()
    reports = query.order_by(BacktestReport.created_at.desc()).offset(skip).limit(limit).all()

    return {"total": total, "reports": reports}


@router.get("/reports/{report_id}", response_model=BacktestResponse)
async def get_backtest_report(report_id: int, db: Session = Depends(get_db)):
    """Get backtest report details."""
    report = db.query(BacktestReport).filter(BacktestReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Backtest report not found")
    return report
