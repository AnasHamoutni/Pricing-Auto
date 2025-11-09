"""Quotation endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any

from ..database import get_db
from ..models.tariff import TariffTable
from ..schemas.quote import QuoteRequest, QuoteResponse
from ..services.pricing import PricingService

router = APIRouter()


@router.post("", response_model=QuoteResponse)
async def get_quote(
    quote_request: QuoteRequest,
    db: Session = Depends(get_db),
):
    """
    Calculate premium quote for individual risk.

    Uses active tariff table or specified tariff_table_id.
    """
    # Get tariff table
    if quote_request.tariff_table_id:
        tariff = (
            db.query(TariffTable)
            .filter(TariffTable.id == quote_request.tariff_table_id)
            .first()
        )
    else:
        tariff = db.query(TariffTable).filter(TariffTable.is_active == True).first()

    if not tariff:
        raise HTTPException(status_code=404, detail="No active tariff table found")

    pricing_service = PricingService()
    try:
        result = pricing_service.calculate_quote(
            tariff_table_path=tariff.table_path,
            risk_features=quote_request.risk_features,
            guarantees=quote_request.guarantees,
            options=quote_request.options,
        )

        return QuoteResponse(
            tariff_table_id=tariff.id,
            pure_premium=result["pure_premium"],
            commercial_premium=result["commercial_premium"],
            premium_by_guarantee=result["by_guarantee"],
            loadings_applied=result["loadings"],
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating quote: {str(e)}")


@router.post("/batch")
async def get_batch_quotes(
    quotes: list[QuoteRequest],
    db: Session = Depends(get_db),
):
    """
    Calculate quotes for multiple risks in batch.

    More efficient than individual quotes.
    """
    # Get active tariff
    tariff = db.query(TariffTable).filter(TariffTable.is_active == True).first()
    if not tariff:
        raise HTTPException(status_code=404, detail="No active tariff table found")

    pricing_service = PricingService()
    try:
        results = []
        for quote_request in quotes:
            result = pricing_service.calculate_quote(
                tariff_table_path=tariff.table_path,
                risk_features=quote_request.risk_features,
                guarantees=quote_request.guarantees,
                options=quote_request.options,
            )
            results.append({
                "pure_premium": result["pure_premium"],
                "commercial_premium": result["commercial_premium"],
                "premium_by_guarantee": result["by_guarantee"],
            })

        return {"tariff_table_id": tariff.id, "quotes": results}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating batch quotes: {str(e)}")
