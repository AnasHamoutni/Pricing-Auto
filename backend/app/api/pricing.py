"""Pricing and tariff table endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from ..database import get_db
from ..models.tariff import TariffTable
from ..models.model_run import ModelRun, ModelStatus
from ..schemas.tariff import TariffTableCreate, TariffTableResponse
from ..services.pricing import PricingService

router = APIRouter()


@router.post("/build_tariff_table", response_model=TariffTableResponse)
async def build_tariff_table(
    tariff_config: TariffTableCreate,
    db: Session = Depends(get_db),
):
    """
    Build tariff table from GLM model.

    Applies loadings to pure premiums to get commercial premiums.
    """
    # Verify model run exists and is completed
    model_run = db.query(ModelRun).filter(ModelRun.id == tariff_config.model_run_id).first()
    if not model_run:
        raise HTTPException(status_code=404, detail="Model run not found")

    if model_run.status != ModelStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Model not yet completed")

    pricing_service = PricingService()
    try:
        result = pricing_service.build_tariff_table(
            model_path=model_run.model_path,
            loadings=tariff_config.loadings,
            options_config=tariff_config.options_config,
        )

        # Create tariff table record
        tariff_table = TariffTable(
            name=tariff_config.name,
            description=tariff_config.description,
            model_run_id=model_run.id,
            base_premium_type="commercial",
            loadings=tariff_config.loadings,
            table_path=result["table_path"],
            is_active=True,
        )
        db.add(tariff_table)
        db.commit()
        db.refresh(tariff_table)

        # Store coefficients
        from ..models.tariff import TariffCoefficient

        for coef_data in result["coefficients"]:
            coef = TariffCoefficient(
                tariff_table_id=tariff_table.id,
                variable_name=coef_data["variable"],
                variable_value=coef_data["value"],
                coefficient=coef_data["coefficient"],
                standard_error=coef_data.get("std_error"),
                is_option=coef_data.get("is_option", False),
                option_type=coef_data.get("option_type"),
                guarantee=coef_data.get("guarantee"),
            )
            db.add(coef)

        db.commit()
        db.refresh(tariff_table)

        return tariff_table

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error building tariff table: {str(e)}")


@router.get("/tariff_tables")
async def list_tariff_tables(
    model_run_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List all tariff tables."""
    query = db.query(TariffTable)

    if model_run_id:
        query = query.filter(TariffTable.model_run_id == model_run_id)
    if is_active is not None:
        query = query.filter(TariffTable.is_active == is_active)

    total = query.count()
    tables = query.order_by(TariffTable.created_at.desc()).offset(skip).limit(limit).all()

    return {"total": total, "tariff_tables": tables}


@router.get("/tariff_tables/{tariff_id}", response_model=TariffTableResponse)
async def get_tariff_table(tariff_id: int, db: Session = Depends(get_db)):
    """Get tariff table details."""
    tariff = db.query(TariffTable).filter(TariffTable.id == tariff_id).first()
    if not tariff:
        raise HTTPException(status_code=404, detail="Tariff table not found")
    return tariff


@router.get("/tariff_tables/{tariff_id}/coefficients")
async def get_coefficients(tariff_id: int, db: Session = Depends(get_db)):
    """Get all coefficients for a tariff table."""
    from ..models.tariff import TariffCoefficient

    tariff = db.query(TariffTable).filter(TariffTable.id == tariff_id).first()
    if not tariff:
        raise HTTPException(status_code=404, detail="Tariff table not found")

    coefficients = (
        db.query(TariffCoefficient)
        .filter(TariffCoefficient.tariff_table_id == tariff_id)
        .all()
    )

    return {"tariff_id": tariff_id, "coefficients": coefficients}


@router.post("/tariff_tables/{tariff_id}/activate")
async def activate_tariff_table(tariff_id: int, db: Session = Depends(get_db)):
    """Activate a tariff table (deactivate others)."""
    tariff = db.query(TariffTable).filter(TariffTable.id == tariff_id).first()
    if not tariff:
        raise HTTPException(status_code=404, detail="Tariff table not found")

    # Deactivate all other tariff tables
    db.query(TariffTable).update({TariffTable.is_active: False})

    # Activate this one
    tariff.is_active = True
    db.commit()

    return {"message": f"Tariff table {tariff_id} activated"}


@router.get("/tariff_tables/{tariff_id}/export")
async def export_tariff_table(
    tariff_id: int,
    format: str = "xlsx",
    db: Session = Depends(get_db),
):
    """Export tariff table to Excel or CSV."""
    tariff = db.query(TariffTable).filter(TariffTable.id == tariff_id).first()
    if not tariff:
        raise HTTPException(status_code=404, detail="Tariff table not found")

    pricing_service = PricingService()
    try:
        export_path = pricing_service.export_tariff_table(tariff.table_path, format)
        return {"export_path": export_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting tariff: {str(e)}")
