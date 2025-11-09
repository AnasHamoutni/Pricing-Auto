"""Data ingestion service."""

import duckdb
import polars as pl
import pyreadstat
from pathlib import Path
from typing import Dict, Any, List


class DataIngestionService:
    """Service for data ingestion and profiling."""

    def load_data(self, file_path: str, file_format: str) -> pl.DataFrame:
        """Load data from file into Polars DataFrame."""
        if file_format == "csv":
            return pl.read_csv(file_path)
        elif file_format == "parquet":
            return pl.read_parquet(file_path)
        elif file_format == "sas":
            # Use pyreadstat for SAS files
            df_pandas, meta = pyreadstat.read_sas7bdat(file_path)
            return pl.from_pandas(df_pandas)
        else:
            raise ValueError(f"Unsupported file format: {file_format}")

    def profile_dataset(self, file_path: str, file_format: str) -> Dict[str, Any]:
        """Generate basic profiling information."""
        df = self.load_data(file_path, file_format)

        # Basic stats
        row_count = df.height
        column_count = df.width

        # Column information
        columns = []
        for col in df.columns:
            col_info = {
                "name": col,
                "type": str(df[col].dtype),
                "null_count": df[col].null_count(),
                "null_percentage": round(df[col].null_count() / row_count * 100, 2),
            }

            # Add cardinality for categorical columns
            if df[col].dtype in [pl.Utf8, pl.Categorical]:
                col_info["unique_count"] = df[col].n_unique()

            # Add basic stats for numeric columns
            if df[col].dtype in [pl.Int32, pl.Int64, pl.Float32, pl.Float64]:
                col_info["min"] = float(df[col].min())
                col_info["max"] = float(df[col].max())
                col_info["mean"] = float(df[col].mean())
                col_info["median"] = float(df[col].median())

            columns.append(col_info)

        return {
            "row_count": row_count,
            "column_count": column_count,
            "columns": columns,
            "sample_rows": df.head(5).to_dicts(),
        }

    def get_preview(
        self, file_path: str, file_format: str, limit: int = 100
    ) -> Dict[str, Any]:
        """Get preview of dataset."""
        df = self.load_data(file_path, file_format)

        return {
            "columns": df.columns,
            "dtypes": {col: str(df[col].dtype) for col in df.columns},
            "rows": df.head(limit).to_dicts(),
            "total_rows": df.height,
        }
