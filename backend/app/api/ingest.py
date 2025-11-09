"""Data ingestion endpoints."""

from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import shutil
from pathlib import Path
import uuid

from ..database import get_db
from ..models.dataset import Dataset, DatasetType
from ..services.ingestion import DataIngestionService
from ..schemas.dataset import DatasetResponse, DatasetListResponse

router = APIRouter()


@router.post("/upload", response_model=DatasetResponse)
async def upload_dataset(
    file: UploadFile = File(...),
    name: str = Form(...),
    dataset_type: DatasetType = Form(...),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    """
    Upload a dataset file (CSV, Parquet, or SAS).

    Returns dataset_id and basic profiling information.
    """
    # Validate file format
    file_format = file.filename.split(".")[-1].lower()
    if file_format not in ["csv", "parquet", "sas7bdat"]:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format: {file_format}. Supported: csv, parquet, sas7bdat",
        )

    # Save file
    file_id = str(uuid.uuid4())
    file_path = Path(f"/data/raw/{file_id}.{file_format}")
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Create dataset record
    dataset = Dataset(
        name=name,
        description=description,
        file_path=str(file_path),
        file_format=file_format if file_format != "sas7bdat" else "sas",
        dataset_type=dataset_type,
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)

    # Profile dataset
    try:
        ingestion_service = DataIngestionService()
        profiling = ingestion_service.profile_dataset(str(file_path), file_format)

        dataset.row_count = profiling["row_count"]
        dataset.column_count = profiling["column_count"]
        dataset.columns = profiling["columns"]
        dataset.profiling = profiling
        dataset.status = "validated"

        db.commit()
        db.refresh(dataset)
    except Exception as e:
        dataset.status = "error"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Error profiling dataset: {str(e)}")

    return dataset


@router.get("/datasets", response_model=DatasetListResponse)
async def list_datasets(
    dataset_type: Optional[DatasetType] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List all datasets with optional filtering."""
    query = db.query(Dataset)

    if dataset_type:
        query = query.filter(Dataset.dataset_type == dataset_type)

    total = query.count()
    datasets = query.order_by(Dataset.created_at.desc()).offset(skip).limit(limit).all()

    return {"total": total, "datasets": datasets}


@router.get("/datasets/{dataset_id}", response_model=DatasetResponse)
async def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    """Get dataset details."""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset


@router.get("/datasets/{dataset_id}/preview")
async def preview_dataset(
    dataset_id: int,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Get a preview of dataset contents."""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    ingestion_service = DataIngestionService()
    preview = ingestion_service.get_preview(dataset.file_path, dataset.file_format, limit)

    return preview


@router.delete("/datasets/{dataset_id}")
async def delete_dataset(dataset_id: int, db: Session = Depends(get_db)):
    """Delete a dataset."""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    # Delete file
    file_path = Path(dataset.file_path)
    if file_path.exists():
        file_path.unlink()

    db.delete(dataset)
    db.commit()

    return {"message": "Dataset deleted successfully"}
