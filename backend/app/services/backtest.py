"""Backtesting service."""

import polars as pl
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List
from datetime import date
import uuid


class BacktestService:
    """Service for backtesting tariff tables."""

    def run_backtest(
        self,
        tariff_table_path: str,
        historical_data_path: str,
        start_date: date,
        end_date: date,
        segments: List[str] = None,
    ) -> Dict[str, Any]:
        """Run backtest analysis."""
        # Load data
        df_tariff = pl.read_parquet(tariff_table_path)
        df_historical = pl.read_parquet(historical_data_path)

        # Filter by date range
        # df_historical = df_historical.filter(
        #     (pl.col("date") >= start_date) & (pl.col("date") <= end_date)
        # )

        # Simplified backtest calculation
        total_premium_before = 1_000_000.0  # Placeholder
        total_claims = 750_000.0  # Placeholder
        total_premium_after = 1_100_000.0  # Placeholder

        loss_ratio_before = total_claims / total_premium_before
        loss_ratio_after = total_claims / total_premium_after

        profit_before = total_premium_before - total_claims
        profit_after = total_premium_after - total_claims

        summary = {
            "total_premium_before": total_premium_before,
            "total_premium_after": total_premium_after,
            "total_claims": total_claims,
            "loss_ratio_before": loss_ratio_before,
            "loss_ratio_after": loss_ratio_after,
            "profit_before": profit_before,
            "profit_after": profit_after,
        }

        # By segment analysis
        by_segment = {}
        if segments:
            for segment in segments:
                by_segment[segment] = {
                    "premium_before": total_premium_before / len(segments),
                    "premium_after": total_premium_after / len(segments),
                    "claims": total_claims / len(segments),
                    "loss_ratio_before": loss_ratio_before,
                    "loss_ratio_after": loss_ratio_after,
                }

        # Generate reports
        pdf_path = self._generate_pdf_report(summary, by_segment)
        excel_path = self._generate_excel_report(summary, by_segment)

        return {
            "summary": summary,
            "by_segment": by_segment,
            "pdf_path": pdf_path,
            "excel_path": excel_path,
        }

    def _generate_pdf_report(
        self, summary: Dict, by_segment: Dict
    ) -> str:
        """Generate PDF report."""
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.pdfgen import canvas

        output_path = Path(f"/reports/backtest_{uuid.uuid4()}.pdf")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        c = canvas.Canvas(str(output_path), pagesize=A4)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, 800, "Backtest Report - Actuelia Afrique")

        c.setFont("Helvetica", 12)
        y = 750
        for key, value in summary.items():
            c.drawString(100, y, f"{key}: {value:,.2f}" if isinstance(value, float) else f"{key}: {value}")
            y -= 20

        c.save()
        return str(output_path)

    def _generate_excel_report(
        self, summary: Dict, by_segment: Dict
    ) -> str:
        """Generate Excel report."""
        output_path = Path(f"/reports/backtest_{uuid.uuid4()}.xlsx")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with pd.ExcelWriter(output_path) as writer:
            # Summary sheet
            df_summary = pd.DataFrame([summary])
            df_summary.to_excel(writer, sheet_name="Summary", index=False)

            # Segment sheet
            if by_segment:
                df_segments = pd.DataFrame(by_segment).T
                df_segments.to_excel(writer, sheet_name="By Segment")

        return str(output_path)
