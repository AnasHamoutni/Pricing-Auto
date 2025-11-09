"""Data joining endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..schemas.join import JoinRequest, JoinResponse
from ..services.join import JoinService
from ..models.dataset import Dataset, DatasetType

router = APIRouter()


@router.post("/execute", response_model=JoinResponse)
async def execute_join(
    join_request: JoinRequest,
    db: Session = Depends(get_db),
):
    """
    Join primes and sinistres datasets.

    Creates an experience dataset combining both datasets.
    """
    # Verify datasets exist
    primes_dataset = (
        db.query(Dataset).filter(Dataset.id == join_request.primes_dataset_id).first()
    )
    sinistres_dataset = (
        db.query(Dataset).filter(Dataset.id == join_request.sinistres_dataset_id).first()
    )

    if not primes_dataset:
        raise HTTPException(status_code=404, detail="Primes dataset not found")
    if not sinistres_dataset:
        raise HTTPException(status_code=404, detail="Sinistres dataset not found")

    # Perform join
    join_service = JoinService()
    try:
        result = join_service.join_datasets(
            primes_path=primes_dataset.file_path,
            sinistres_path=sinistres_dataset.file_path,
            join_keys=join_request.join_keys,
            primes_format=primes_dataset.file_format,
            sinistres_format=sinistres_dataset.file_format,
        )

        # Create experience dataset record
        experience_dataset = Dataset(
            name=join_request.name or f"Experience_{primes_dataset.id}_{sinistres_dataset.id}",
            description=join_request.description or "Joined primes and sinistres",
            file_path=result["output_path"],
            file_format="parquet",
            dataset_type=DatasetType.EXPERIENCE,
            row_count=result["row_count"],
            column_count=result["column_count"],
            status="validated",
        )
        db.add(experience_dataset)
        db.commit()
        db.refresh(experience_dataset)

        return {
            "dataset_id": experience_dataset.id,
            "output_path": result["output_path"],
            "row_count": result["row_count"],
            "join_stats": result["stats"],
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error joining datasets: {str(e)}")


@router.post("/prepare")
async def prepare_data(
    dataset_id: int,
    encoding_config: dict = None,
    binning_config: dict = None,
    train_test_split: float = 0.8,
    db: Session = Depends(get_db),
):
    """
    Prepare data for modeling.

    Applies encoding, binning, outlier treatment, and train/test split.
    """
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    join_service = JoinService()
    try:
        result = join_service.prepare_for_modeling(
            dataset.file_path,
            encoding_config=encoding_config or {},
            binning_config=binning_config or {},
            train_test_split=train_test_split,
        )

        return {
            "message": "Data prepared successfully",
            "train_path": result["train_path"],
            "test_path": result["test_path"],
            "train_rows": result["train_rows"],
            "test_rows": result["test_rows"],
            "transformations_applied": result["transformations"],
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error preparing data: {str(e)}")
