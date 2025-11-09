"""Data mapping endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models.mapping import Mapping
from ..models.dataset import Dataset
from ..schemas.mapping import MappingCreate, MappingResponse, MappingListResponse
from ..services.mapping import MappingService

router = APIRouter()


@router.post("/save", response_model=MappingResponse)
async def save_mapping(
    mapping_data: MappingCreate,
    db: Session = Depends(get_db),
):
    """
    Save a mapping configuration.

    The mapping defines how source columns map to target schema.
    """
    # Verify dataset exists
    dataset = db.query(Dataset).filter(Dataset.id == mapping_data.dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    # Validate mapping rules
    mapping_service = MappingService()
    try:
        validation_result = mapping_service.validate_mapping(
            dataset.file_path, dataset.file_format, mapping_data.rules
        )
        if not validation_result["valid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid mapping: {validation_result['errors']}",
            )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Mapping validation error: {str(e)}")

    # Create mapping
    mapping = Mapping(
        name=mapping_data.name,
        description=mapping_data.description,
        dataset_id=mapping_data.dataset_id,
        rules=mapping_data.rules,
    )
    db.add(mapping)
    db.commit()
    db.refresh(mapping)

    return mapping


@router.get("/mappings", response_model=MappingListResponse)
async def list_mappings(
    dataset_id: int = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List all mappings."""
    query = db.query(Mapping)

    if dataset_id:
        query = query.filter(Mapping.dataset_id == dataset_id)

    total = query.count()
    mappings = query.order_by(Mapping.created_at.desc()).offset(skip).limit(limit).all()

    return {"total": total, "mappings": mappings}


@router.get("/mappings/{mapping_id}", response_model=MappingResponse)
async def get_mapping(mapping_id: int, db: Session = Depends(get_db)):
    """Get mapping details."""
    mapping = db.query(Mapping).filter(Mapping.id == mapping_id).first()
    if not mapping:
        raise HTTPException(status_code=404, detail="Mapping not found")
    return mapping


@router.post("/mappings/{mapping_id}/apply")
async def apply_mapping(
    mapping_id: int,
    output_format: str = "parquet",
    db: Session = Depends(get_db),
):
    """
    Apply mapping to dataset and save transformed data.

    Returns path to transformed dataset.
    """
    mapping = db.query(Mapping).filter(Mapping.id == mapping_id).first()
    if not mapping:
        raise HTTPException(status_code=404, detail="Mapping not found")

    dataset = db.query(Dataset).filter(Dataset.id == mapping.dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    mapping_service = MappingService()
    try:
        output_path = mapping_service.apply_mapping(
            dataset.file_path,
            dataset.file_format,
            mapping.rules,
            output_format,
        )

        dataset.status = "mapped"
        db.commit()

        return {
            "message": "Mapping applied successfully",
            "output_path": output_path,
            "dataset_id": dataset.id,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error applying mapping: {str(e)}")


@router.get("/required-fields")
async def get_required_fields():
    """Get list of required fields for the target schema."""
    return {
        "required_fields": {
            "exposure_fields": [
                "date_debut",
                "date_fin",
                "prime_ttc",
                "garantie",
                "exposition",
            ],
            "claims_fields": [
                "date_survenance",
                "date_declaration",
                "garantie",
                "montant_sinistre",
                "statut",
            ],
            "tariff_fields": [
                "zone",
                "usage",
                "energie",
                "age_vehicule",
                "age_conducteur",
                "bonus_malus",
            ],
            "optional_fields": [
                "franchise",
                "plafond",
                "numero_police",
                "numero_sinistre",
            ],
        }
    }
