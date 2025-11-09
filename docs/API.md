# API Reference

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

Version 1.0 : Pas d'authentification (localhost uniquement)
Version 2.0 : JWT tokens

## Endpoints

### Health Check

```http
GET /health
```

**Response**
```json
{
  "status": "healthy"
}
```

---

### Data Ingestion

#### Upload Dataset

```http
POST /ingest/upload
```

**Request**
- Content-Type: `multipart/form-data`
- Body:
  - `file`: File (CSV, Parquet, SAS)
  - `name`: string
  - `dataset_type`: "primes" | "sinistres"
  - `description`: string (optional)

**Response**
```json
{
  "id": 1,
  "name": "Primes 2023",
  "dataset_type": "primes",
  "file_format": "csv",
  "row_count": 10000,
  "column_count": 15,
  "status": "validated",
  "created_at": "2024-01-01T00:00:00"
}
```

#### List Datasets

```http
GET /ingest/datasets?dataset_type=primes&skip=0&limit=100
```

**Response**
```json
{
  "total": 5,
  "datasets": [...]
}
```

#### Get Dataset

```http
GET /ingest/datasets/{dataset_id}
```

#### Preview Dataset

```http
GET /ingest/datasets/{dataset_id}/preview?limit=100
```

---

### Mapping

#### Save Mapping

```http
POST /mapping/save
```

**Request**
```json
{
  "name": "Mapping Primes 2023",
  "dataset_id": 1,
  "rules": {
    "date_debut": {
      "source": "DATE_EFFET",
      "type": "date",
      "format": "%Y-%m-%d"
    },
    "prime_ttc": {
      "source": "PRIME_TTC",
      "type": "float"
    }
  }
}
```

#### List Mappings

```http
GET /mapping/mappings?dataset_id=1
```

#### Apply Mapping

```http
POST /mapping/mappings/{mapping_id}/apply?output_format=parquet
```

---

### Join

#### Execute Join

```http
POST /join/execute
```

**Request**
```json
{
  "name": "Experience 2023",
  "primes_dataset_id": 1,
  "sinistres_dataset_id": 2,
  "join_keys": ["numero_police", "garantie"]
}
```

**Response**
```json
{
  "dataset_id": 3,
  "output_path": "/data/processed/experience_xxx.parquet",
  "row_count": 10000,
  "join_stats": {
    "primes_count": 10000,
    "sinistres_count": 2000,
    "matched_count": 1800
  }
}
```

---

### Modeling

#### Run GLM Model

```http
POST /model/run_glm
```

**Request**
```json
{
  "name": "Fréquence RC",
  "dataset_id": 3,
  "model_type": "frequency",
  "model_family": "poisson",
  "features": ["zone", "usage", "age_conducteur"],
  "formula": "frequency ~ zone + usage + C(age_conducteur)"
}
```

**Response**
```json
{
  "id": 1,
  "name": "Fréquence RC",
  "status": "running",
  "task_id": "abc-123-def",
  "created_at": "2024-01-01T00:00:00"
}
```

#### Get Model Status

```http
GET /model/runs/{model_run_id}/status
```

**Response**
```json
{
  "model_run_id": 1,
  "status": "completed",
  "celery_status": "SUCCESS",
  "progress": {
    "stage": "completed",
    "progress": 100
  }
}
```

#### Get Best Model

```http
GET /model/best/{criteria}?dataset_id=3&model_type=frequency
```

Criteria: `aic`, `bic`, `deviance`, `cv_score`

---

### Pricing

#### Build Tariff Table

```http
POST /pricing/build_tariff_table
```

**Request**
```json
{
  "name": "Tarif 2024",
  "model_run_id": 1,
  "loadings": {
    "frais_gestion": 0.15,
    "commissions": 0.12,
    "marge": 0.10,
    "taxes": 0.14
  }
}
```

#### List Tariff Tables

```http
GET /pricing/tariff_tables?is_active=true
```

#### Get Coefficients

```http
GET /pricing/tariff_tables/{tariff_id}/coefficients
```

---

### Backtesting

#### Run Backtest

```http
POST /backtest/run
```

**Request**
```json
{
  "name": "Backtest 2023",
  "tariff_table_id": 1,
  "historical_data_path": "/data/processed/experience_2023.parquet",
  "start_date": "2023-01-01",
  "end_date": "2023-12-31",
  "segments": ["zone", "usage"]
}
```

**Response**
```json
{
  "id": 1,
  "total_premium_before": 10000000,
  "total_premium_after": 11000000,
  "total_claims": 7500000,
  "loss_ratio_before": 0.75,
  "loss_ratio_after": 0.68,
  "profit_before": 2500000,
  "profit_after": 3500000
}
```

---

### Export

#### Export PDF

```http
GET /export/{report_id}.pdf
```

#### Export Excel

```http
GET /export/{report_id}.xlsx
```

---

### Quotation

#### Get Quote

```http
POST /quote
```

**Request**
```json
{
  "risk_features": {
    "zone": "Zone_1",
    "usage": "Privé",
    "energie": "Diesel",
    "age_vehicule": 3,
    "age_conducteur": 35,
    "bonus_malus": 0.8,
    "puissance_fiscale": 8
  },
  "guarantees": ["RC", "Collision"],
  "options": {
    "franchise_collision": 1000,
    "plafond_rc": 10000000
  }
}
```

**Response**
```json
{
  "tariff_table_id": 1,
  "pure_premium": 850.50,
  "commercial_premium": 1105.65,
  "premium_by_guarantee": {
    "RC": 705.65,
    "Collision": 400.00
  },
  "loadings_applied": {
    "total": 0.30
  }
}
```

## Error Responses

### 400 Bad Request

```json
{
  "detail": "Invalid mapping rules"
}
```

### 404 Not Found

```json
{
  "detail": "Dataset not found"
}
```

### 500 Internal Server Error

```json
{
  "detail": "Error processing request"
}
```

## Rate Limiting

Pas de rate limiting en v1.0 (localhost uniquement)

## Webhooks (futur)

Notifications pour :
- Fin d'entraînement de modèle
- Fin de backtest
- Erreurs
