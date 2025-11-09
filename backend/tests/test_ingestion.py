"""Tests for data ingestion service."""

import pytest
import polars as pl
from pathlib import Path
from app.services.ingestion import DataIngestionService


@pytest.fixture
def sample_csv_file(tmp_path):
    """Create a sample CSV file."""
    data = {
        "col1": [1, 2, 3],
        "col2": ["a", "b", "c"],
        "col3": [1.1, 2.2, 3.3],
    }
    df = pl.DataFrame(data)
    file_path = tmp_path / "sample.csv"
    df.write_csv(file_path)
    return str(file_path)


def test_load_csv_data(sample_csv_file):
    """Test loading CSV data."""
    service = DataIngestionService()
    df = service.load_data(sample_csv_file, "csv")

    assert df.height == 3
    assert df.width == 3
    assert "col1" in df.columns


def test_profile_dataset(sample_csv_file):
    """Test dataset profiling."""
    service = DataIngestionService()
    profile = service.profile_dataset(sample_csv_file, "csv")

    assert profile["row_count"] == 3
    assert profile["column_count"] == 3
    assert len(profile["columns"]) == 3
    assert "sample_rows" in profile


def test_get_preview(sample_csv_file):
    """Test dataset preview."""
    service = DataIngestionService()
    preview = service.get_preview(sample_csv_file, "csv", limit=2)

    assert preview["total_rows"] == 3
    assert len(preview["rows"]) == 2
    assert "col1" in preview["columns"]
