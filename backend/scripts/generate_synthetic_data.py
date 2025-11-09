"""Generate synthetic data for demo."""

import polars as pl
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

np.random.seed(42)


def generate_primes_data(n_rows: int = 10000) -> pl.DataFrame:
    """Generate synthetic primes (exposure) data."""
    start_date = datetime(2022, 1, 1)

    data = {
        "numero_police": [f"POL{i:06d}" for i in range(n_rows)],
        "date_debut": [
            start_date + timedelta(days=np.random.randint(0, 730))
            for _ in range(n_rows)
        ],
        "date_fin": [],
        "prime_ttc": np.random.lognormal(7, 0.5, n_rows).round(2),
        "garantie": np.random.choice(
            ["RC", "Collision", "Vol", "Incendie", "Bris_de_glace"], n_rows
        ),
        "zone": np.random.choice(["Zone_1", "Zone_2", "Zone_3"], n_rows),
        "usage": np.random.choice(["Privé", "Commercial", "Taxi"], n_rows),
        "energie": np.random.choice(["Essence", "Diesel", "Electrique"], n_rows),
        "age_vehicule": np.random.randint(0, 20, n_rows),
        "age_conducteur": np.random.randint(18, 75, n_rows),
        "bonus_malus": np.random.uniform(0.5, 2.0, n_rows).round(2),
        "puissance_fiscale": np.random.randint(4, 20, n_rows),
        "exposition": np.ones(n_rows),
    }

    # Calculate end date (1 year after start)
    data["date_fin"] = [
        d + timedelta(days=365) for d in data["date_debut"]
    ]

    return pl.DataFrame(data)


def generate_sinistres_data(n_rows: int = 2000) -> pl.DataFrame:
    """Generate synthetic sinistres (claims) data."""
    start_date = datetime(2022, 1, 1)

    data = {
        "numero_sinistre": [f"SIN{i:06d}" for i in range(n_rows)],
        "numero_police": [f"POL{np.random.randint(0, 10000):06d}" for _ in range(n_rows)],
        "date_survenance": [
            start_date + timedelta(days=np.random.randint(0, 730))
            for _ in range(n_rows)
        ],
        "date_declaration": [],
        "garantie": np.random.choice(
            ["RC", "Collision", "Vol", "Incendie", "Bris_de_glace"], n_rows
        ),
        "montant_sinistre": np.random.lognormal(8, 1.2, n_rows).round(2),
        "statut": np.random.choice(["Clos", "Ouvert", "Provisoire"], n_rows),
        "franchise": np.random.choice([0, 500, 1000, 2000], n_rows),
    }

    # Declaration date is 1-30 days after occurrence
    data["date_declaration"] = [
        d + timedelta(days=np.random.randint(1, 30))
        for d in data["date_survenance"]
    ]

    return pl.DataFrame(data)


def main():
    """Generate and save synthetic data."""
    print("Generating synthetic data...")

    # Create output directory
    output_dir = Path("/data/synthetic")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate primes data
    print("Generating primes data...")
    df_primes = generate_primes_data(10000)
    primes_path = output_dir / "primes_sample.parquet"
    df_primes.write_parquet(primes_path)
    print(f"  Saved {len(df_primes)} rows to {primes_path}")

    # Also save as CSV
    df_primes.write_csv(output_dir / "primes_sample.csv")

    # Generate sinistres data
    print("Generating sinistres data...")
    df_sinistres = generate_sinistres_data(2000)
    sinistres_path = output_dir / "sinistres_sample.parquet"
    df_sinistres.write_parquet(sinistres_path)
    print(f"  Saved {len(df_sinistres)} rows to {sinistres_path}")

    # Also save as CSV
    df_sinistres.write_csv(output_dir / "sinistres_sample.csv")

    print("\nSynthetic data generation complete!")
    print(f"  Primes: {primes_path}")
    print(f"  Sinistres: {sinistres_path}")


if __name__ == "__main__":
    main()
