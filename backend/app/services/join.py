"""Data joining service."""

import polars as pl
from pathlib import Path
from typing import Dict, Any, List
import uuid


class JoinService:
    """Service for joining datasets."""

    def join_datasets(
        self,
        primes_path: str,
        sinistres_path: str,
        join_keys: List[str],
        primes_format: str = "parquet",
        sinistres_format: str = "parquet",
    ) -> Dict[str, Any]:
        """Join primes and sinistres datasets."""
        from .ingestion import DataIngestionService

        ingestion_service = DataIngestionService()

        # Load datasets
        df_primes = ingestion_service.load_data(primes_path, primes_format)
        df_sinistres = ingestion_service.load_data(sinistres_path, sinistres_format)

        # Perform left join (all primes, with matching sinistres)
        df_joined = df_primes.join(
            df_sinistres, on=join_keys, how="left", suffix="_sinistre"
        )

        # Save joined dataset
        output_path = Path(f"/data/processed/experience_{uuid.uuid4()}.parquet")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df_joined.write_parquet(output_path)

        # Calculate join stats
        stats = {
            "primes_count": df_primes.height,
            "sinistres_count": df_sinistres.height,
            "joined_count": df_joined.height,
            "matched_count": df_joined.filter(
                pl.col(join_keys[0] + "_sinistre").is_not_null()
            ).height
            if join_keys
            else 0,
        }

        return {
            "output_path": str(output_path),
            "row_count": df_joined.height,
            "column_count": df_joined.width,
            "stats": stats,
        }

    def prepare_for_modeling(
        self,
        file_path: str,
        encoding_config: Dict[str, Any] = None,
        binning_config: Dict[str, Any] = None,
        train_test_split: float = 0.8,
    ) -> Dict[str, Any]:
        """Prepare data for modeling."""
        import polars as pl

        df = pl.read_parquet(file_path)

        # Apply encoding (one-hot, label encoding, etc.)
        if encoding_config:
            for col, method in encoding_config.items():
                if method == "onehot" and col in df.columns:
                    df = df.with_columns(pl.col(col).cast(pl.Categorical))

        # Apply binning
        if binning_config:
            for col, bins in binning_config.items():
                if col in df.columns:
                    # Simple binning implementation
                    df = df.with_columns(
                        pl.col(col).cut(bins).alias(f"{col}_binned")
                    )

        # Train/test split
        n_train = int(len(df) * train_test_split)
        df_train = df[:n_train]
        df_test = df[n_train:]

        # Save splits
        train_path = Path(f"/data/processed/train_{uuid.uuid4()}.parquet")
        test_path = Path(f"/data/processed/test_{uuid.uuid4()}.parquet")

        df_train.write_parquet(train_path)
        df_test.write_parquet(test_path)

        return {
            "train_path": str(train_path),
            "test_path": str(test_path),
            "train_rows": len(df_train),
            "test_rows": len(df_test),
            "transformations": {
                "encoding": encoding_config or {},
                "binning": binning_config or {},
            },
        }
