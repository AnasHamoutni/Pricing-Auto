"""Data mapping service."""

import polars as pl
from pathlib import Path
from typing import Dict, Any
import uuid


class MappingService:
    """Service for data mapping and transformation."""

    def validate_mapping(
        self, file_path: str, file_format: str, rules: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validate mapping rules against dataset."""
        from .ingestion import DataIngestionService

        ingestion_service = DataIngestionService()
        df = ingestion_service.load_data(file_path, file_format)

        errors = []

        for target_field, rule in rules.items():
            source_field = rule.get("source")

            # Check if source field exists
            if source_field not in df.columns:
                errors.append(f"Source field '{source_field}' not found in dataset")

        return {"valid": len(errors) == 0, "errors": errors}

    def apply_mapping(
        self,
        file_path: str,
        file_format: str,
        rules: Dict[str, Any],
        output_format: str = "parquet",
    ) -> str:
        """Apply mapping rules to dataset."""
        from .ingestion import DataIngestionService

        ingestion_service = DataIngestionService()
        df = ingestion_service.load_data(file_path, file_format)

        # Apply transformations
        mapped_data = {}

        for target_field, rule in rules.items():
            source_field = rule.get("source")
            data_type = rule.get("type", "string")

            col_data = df[source_field]

            # Type conversion
            if data_type == "float":
                col_data = col_data.cast(pl.Float64, strict=False)
            elif data_type == "int":
                col_data = col_data.cast(pl.Int64, strict=False)
            elif data_type == "date":
                date_format = rule.get("format", "%Y-%m-%d")
                col_data = pl.col(source_field).str.strptime(pl.Date, date_format)
            elif data_type == "string":
                col_data = col_data.cast(pl.Utf8)

            mapped_data[target_field] = col_data

        # Create new DataFrame with mapped columns
        mapped_df = df.select([
            pl.col(rule["source"]).alias(target_field)
            for target_field, rule in rules.items()
        ])

        # Save mapped data
        output_path = Path(f"/data/processed/mapped_{uuid.uuid4()}.{output_format}")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if output_format == "parquet":
            mapped_df.write_parquet(output_path)
        elif output_format == "csv":
            mapped_df.write_csv(output_path)

        return str(output_path)
