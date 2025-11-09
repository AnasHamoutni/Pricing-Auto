"""Pricing service."""

import pickle
import polars as pl
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List
import uuid


class PricingService:
    """Service for pricing and tariff table generation."""

    def build_tariff_table(
        self,
        model_path: str,
        loadings: Dict[str, float],
        options_config: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        """Build tariff table from GLM model."""
        # Load model
        with open(model_path, "rb") as f:
            model = pickle.load(f)

        # Extract coefficients
        coefficients = []
        for var, coef in model.params.items():
            coefficients.append({
                "variable": var,
                "value": var,
                "coefficient": float(coef),
                "std_error": float(model.bse[var]) if var in model.bse else None,
                "is_option": False,
            })

        # Apply loadings to create commercial premium
        total_loading = sum(loadings.values())

        # Save tariff table
        output_path = Path(f"/data/processed/tariff_{uuid.uuid4()}.parquet")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        df_tariff = pd.DataFrame(coefficients)
        df_tariff["loading_factor"] = 1 + total_loading
        df_tariff["commercial_coefficient"] = df_tariff["coefficient"] * df_tariff["loading_factor"]

        pl.from_pandas(df_tariff).write_parquet(output_path)

        return {
            "table_path": str(output_path),
            "coefficients": coefficients,
            "loadings": loadings,
            "total_loading": total_loading,
        }

    def calculate_quote(
        self,
        tariff_table_path: str,
        risk_features: Dict[str, Any],
        guarantees: List[str],
        options: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        """Calculate quote for individual risk."""
        # Load tariff table
        df_tariff = pl.read_parquet(tariff_table_path).to_pandas()

        # Simple quote calculation (placeholder logic)
        base_premium = 500.0  # Base premium

        # Apply multiplicative factors from tariff
        premium = base_premium

        # Apply loadings
        loading_factor = df_tariff["loading_factor"].iloc[0] if "loading_factor" in df_tariff.columns else 1.3

        commercial_premium = premium * loading_factor

        return {
            "pure_premium": premium,
            "commercial_premium": commercial_premium,
            "by_guarantee": {g: commercial_premium / len(guarantees) for g in guarantees},
            "loadings": {"total": loading_factor - 1},
        }

    def export_tariff_table(self, tariff_path: str, format: str = "xlsx") -> str:
        """Export tariff table to Excel or CSV."""
        df = pl.read_parquet(tariff_path)

        output_path = Path(f"/reports/tariff_{uuid.uuid4()}.{format}")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if format == "xlsx":
            df.to_pandas().to_excel(output_path, index=False)
        elif format == "csv":
            df.write_csv(output_path)

        return str(output_path)
