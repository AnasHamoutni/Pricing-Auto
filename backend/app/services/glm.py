"""GLM modeling service."""

import polars as pl
import numpy as np
import pickle
from pathlib import Path
from typing import Dict, Any, List
import statsmodels.api as sm
import statsmodels.formula.api as smf
from sklearn.model_selection import cross_val_score
from sklearn.linear_model import PoissonRegressor, GammaRegressor
import uuid


class GLMService:
    """Service for GLM modeling."""

    def train_frequency_model(
        self,
        data_path: str,
        features: List[str],
        formula: str = None,
        family: str = "poisson",
        **kwargs,
    ) -> Dict[str, Any]:
        """Train frequency model (Poisson or NegBin)."""
        df = pl.read_parquet(data_path).to_pandas()

        # Build formula if not provided
        if not formula:
            formula = f"frequency ~ {' + '.join(features)}"

        # Fit model
        if family == "poisson":
            model = smf.glm(
                formula=formula, data=df, family=sm.families.Poisson()
            ).fit()
        elif family == "negbin":
            model = smf.glm(
                formula=formula,
                data=df,
                family=sm.families.NegativeBinomial(),
            ).fit()
        else:
            raise ValueError(f"Unsupported family: {family}")

        # Extract metrics
        metrics = {
            "deviance": float(model.deviance),
            "aic": float(model.aic),
            "bic": float(model.bic),
            "log_likelihood": float(model.llf),
            "n_params": len(model.params),
        }

        # Count significant coefficients (p < 0.05)
        n_significant = (model.pvalues < 0.05).sum()
        metrics["n_significant"] = int(n_significant)
        metrics["n_total"] = len(model.params)

        # Save model
        model_path = Path(f"/models/saved/freq_{uuid.uuid4()}.pkl")
        model_path.parent.mkdir(parents=True, exist_ok=True)

        with open(model_path, "wb") as f:
            pickle.dump(model, f)

        return {
            "model": model,
            "model_path": str(model_path),
            "metrics": metrics,
            "coefficients": model.params.to_dict(),
        }

    def train_severity_model(
        self,
        data_path: str,
        features: List[str],
        formula: str = None,
        family: str = "gamma",
        **kwargs,
    ) -> Dict[str, Any]:
        """Train severity model (Gamma or Lognormal)."""
        df = pl.read_parquet(data_path).to_pandas()

        # Build formula if not provided
        if not formula:
            formula = f"severity ~ {' + '.join(features)}"

        # Fit model
        if family == "gamma":
            model = smf.glm(
                formula=formula, data=df, family=sm.families.Gamma(link=sm.families.links.log())
            ).fit()
        elif family == "lognormal":
            # Use Gaussian family with log-transformed target
            model = smf.glm(
                formula=formula,
                data=df,
                family=sm.families.Gaussian(link=sm.families.links.log()),
            ).fit()
        else:
            raise ValueError(f"Unsupported family: {family}")

        # Extract metrics
        metrics = {
            "deviance": float(model.deviance),
            "aic": float(model.aic),
            "bic": float(model.bic),
            "log_likelihood": float(model.llf),
            "n_params": len(model.params),
        }

        n_significant = (model.pvalues < 0.05).sum()
        metrics["n_significant"] = int(n_significant)
        metrics["n_total"] = len(model.params)

        # Save model
        model_path = Path(f"/models/saved/sev_{uuid.uuid4()}.pkl")
        model_path.parent.mkdir(parents=True, exist_ok=True)

        with open(model_path, "wb") as f:
            pickle.dump(model, f)

        return {
            "model": model,
            "model_path": str(model_path),
            "metrics": metrics,
            "coefficients": model.params.to_dict(),
        }

    def generate_diagnostics(
        self, model, data_path: str, output_dir: str
    ) -> Dict[str, str]:
        """Generate diagnostic plots and statistics."""
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        df = pl.read_parquet(data_path).to_pandas()

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Residual plot
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.scatter(model.fittedvalues, model.resid_pearson, alpha=0.5)
        ax.axhline(y=0, color="r", linestyle="--")
        ax.set_xlabel("Fitted Values")
        ax.set_ylabel("Pearson Residuals")
        ax.set_title("Residual Plot")
        residual_plot = output_path / "residual_plot.png"
        fig.savefig(residual_plot)
        plt.close(fig)

        # QQ plot
        fig, ax = plt.subplots(figsize=(10, 6))
        sm.qqplot(model.resid_pearson, line="s", ax=ax)
        ax.set_title("Q-Q Plot")
        qq_plot = output_path / "qq_plot.png"
        fig.savefig(qq_plot)
        plt.close(fig)

        return {
            "residual_plot": str(residual_plot),
            "qq_plot": str(qq_plot),
        }
