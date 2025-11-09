# Actuelia Afrique – Auto Pricing Suite

**Suite complète de tarification automobile pour le marché africain**

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green)
![React](https://img.shields.io/badge/React-18.2-blue)

## 📋 Table des matières

- [Vue d'ensemble](#vue-densemble)
- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Démarrage rapide](#démarrage-rapide)
- [Guide d'utilisation](#guide-dutilisation)
- [API Documentation](#api-documentation)
- [Développement](#développement)
- [Tests](#tests)
- [Contribution](#contribution)

## 🎯 Vue d'ensemble

Actuelia Afrique Auto Pricing Suite est une solution complète de tarification pour l'assurance automobile, spécialement conçue pour le marché marocain et africain. Elle permet :

- **Ingestion de données** : Import de fichiers CSV, Parquet, SAS
- **Préparation** : Mapping, jointure, nettoyage
- **Modélisation GLM** : Fréquence × Sévérité avec sélection automatique
- **Tarification** : Génération de tables tarifaires avec chargements
- **Backtesting** : Analyse d'impact avant/après
- **Devis** : Calcul de primes individuelles

## ✨ Fonctionnalités

### 🔄 Pipeline complet de tarification

1. **Ingestion de données**
   - Formats supportés : CSV, Parquet, SAS (.sas7bdat)
   - Profiling automatique
   - Preview et validation

2. **Mapping de champs**
   - Interface visuelle de mapping
   - Transformations et validations
   - Schéma cible configurable

3. **Jointure de données**
   - Join Primes × Sinistres
   - Gestion des multi-garanties
   - Dataset d'expérience

4. **Modélisation GLM**
   - Fréquence : Poisson, Binomiale Négative
   - Sévérité : Gamma, Lognormale, Tweedie
   - Cross-validation
   - Diagnostics automatiques (résidus, VIF, calibration)

5. **Tarification**
   - Prime pure → Prime commerciale
   - Chargements configurables
   - Gestion des options (franchises, plafonds)
   - Export Excel/CSV

6. **Backtesting**
   - Analyse avant/après
   - Segmentation
   - Rapports PDF et Excel

7. **Devis en ligne**
   - Calcul de prime individuelle
   - API REST
   - Batch quotation

## 🏗️ Architecture

### Stack technique

**Backend**
- Python 3.11
- FastAPI (API REST)
- SQLAlchemy + PostgreSQL
- Celery + Redis (tâches asynchrones)
- DuckDB + Polars (traitement de données)
- Scikit-learn + Statsmodels (GLM)

**Frontend**
- React 18 + TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- TanStack Query
- React Router

**Infrastructure**
- Docker + Docker Compose
- PostgreSQL 15
- Redis 7

### Arborescence

```
actuelia-auto-pricing/
├── backend/                 # API FastAPI
│   ├── app/
│   │   ├── api/            # Endpoints REST
│   │   ├── models/         # Models SQLAlchemy
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Logique métier
│   │   ├── tasks/          # Tâches Celery
│   │   └── core/           # Configuration
│   ├── tests/              # Tests pytest
│   ├── scripts/            # Scripts utilitaires
│   └── alembic/            # Migrations DB
├── frontend/               # Application React
│   ├── src/
│   │   ├── components/     # Composants UI
│   │   ├── pages/          # Pages
│   │   ├── services/       # API client
│   │   └── lib/            # Utilitaires
├── data/                   # Données
│   ├── raw/               # Données brutes
│   ├── processed/         # Données traitées
│   └── synthetic/         # Données de démo
├── models/                 # Modèles sauvegardés
├── reports/                # Rapports générés
├── notebooks/              # Jupyter notebooks
├── docker-compose.yml
├── Makefile
└── README.md
```

## 📦 Prérequis

- Docker Desktop (ou Docker + Docker Compose)
- Git
- 8 GB RAM minimum
- 10 GB espace disque

## 🚀 Installation

### 1. Cloner le repository

```bash
git clone <repository-url>
cd Pricing-Auto
```

### 2. Créer le fichier d'environnement

```bash
cp .env.example .env
```

### 3. Build et démarrage

```bash
make build
make up
```

Les services seront disponibles sur :
- **Frontend** : http://localhost:5173
- **Backend API** : http://localhost:8000
- **API Docs** : http://localhost:8000/docs
- **Flower (Celery)** : http://localhost:5555

## ⚡ Démarrage rapide

### Commandes principales

```bash
# Démarrer tous les services
make up

# Générer des données synthétiques
make seed

# Voir les logs
make logs

# Arrêter les services
make down

# Lancer les tests
make test

# Pipeline de démo complet
make demo
```

### Premier projet (via UI)

1. **Accéder à l'interface** : http://localhost:5173

2. **Ingestion** :
   - Aller dans "Ingestion"
   - Téléverser `/data/synthetic/primes_sample.csv`
   - Téléverser `/data/synthetic/sinistres_sample.csv`

3. **Mapping** :
   - Créer un mapping pour chaque dataset
   - Associer les champs source → cible

4. **Jointure** :
   - Joindre primes et sinistres
   - Sélectionner les clés de jointure

5. **Modélisation** :
   - Lancer un modèle de fréquence (Poisson)
   - Lancer un modèle de sévérité (Gamma)

6. **Tarification** :
   - Construire la table tarifaire
   - Définir les chargements

7. **Backtesting** :
   - Lancer un backtest
   - Télécharger les rapports

## 📖 Guide d'utilisation

### 1. Ingestion de données

#### Formats supportés

- **CSV** : Délimiteur détecté automatiquement
- **Parquet** : Format recommandé pour les gros volumes
- **SAS** : `.sas7bdat` (via pyreadstat)

#### Champs requis

**Primes/Expositions** :
- `date_debut`, `date_fin` : Période de couverture
- `prime_ttc` : Prime totale
- `garantie` : Type de garantie
- `exposition` : Durée d'exposition (généralement 1)
- Variables tarifaires : zone, usage, énergie, âge, etc.

**Sinistres** :
- `date_survenance`, `date_declaration`
- `montant_sinistre`
- `garantie`
- `statut` : Clos, Ouvert, Provisoire

#### API Example

```python
import requests

files = {'file': open('primes.csv', 'rb')}
data = {
    'name': 'Primes 2023',
    'dataset_type': 'primes',
    'description': 'Données de primes 2023'
}

response = requests.post(
    'http://localhost:8000/api/v1/ingest/upload',
    files=files,
    data=data
)
dataset = response.json()
print(f"Dataset ID: {dataset['id']}")
```

### 2. Mapping de champs

Le mapping permet de transformer vos colonnes sources vers le schéma requis.

**Exemple de configuration** :

```json
{
  "date_debut": {
    "source": "DATE_EFFET",
    "type": "date",
    "format": "%Y-%m-%d"
  },
  "prime_ttc": {
    "source": "PRIME_TTC",
    "type": "float"
  },
  "zone": {
    "source": "CODE_ZONE",
    "type": "string"
  }
}
```

### 3. Modélisation GLM

#### Modèle de fréquence

```python
model_config = {
    "name": "Fréquence RC",
    "dataset_id": 1,
    "model_type": "frequency",
    "model_family": "poisson",
    "features": ["zone", "usage", "age_conducteur", "bonus_malus"],
    "formula": "frequency ~ zone + usage + age_conducteur + bonus_malus"
}

response = requests.post(
    'http://localhost:8000/api/v1/model/run_glm',
    json=model_config
)
```

#### Modèle de sévérité

```python
model_config = {
    "name": "Sévérité RC",
    "dataset_id": 1,
    "model_type": "severity",
    "model_family": "gamma",
    "features": ["zone", "energie", "puissance_fiscale"]
}
```

### 4. Tarification

```python
tariff_config = {
    "name": "Tarif 2024",
    "model_run_id": 1,
    "loadings": {
        "frais_gestion": 0.15,
        "commissions": 0.12,
        "marge": 0.10,
        "taxes": 0.14
    }
}

response = requests.post(
    'http://localhost:8000/api/v1/pricing/build_tariff_table',
    json=tariff_config
)
```

### 5. Devis

```python
quote_request = {
    "risk_features": {
        "zone": "Zone_1",
        "usage": "Privé",
        "energie": "Diesel",
        "age_vehicule": 3,
        "age_conducteur": 35,
        "bonus_malus": 0.8
    },
    "guarantees": ["RC", "Collision"],
    "options": {
        "franchise_collision": 1000
    }
}

response = requests.post(
    'http://localhost:8000/api/v1/quote',
    json=quote_request
)
prime = response.json()
print(f"Prime commerciale: {prime['commercial_premium']} MAD")
```

## 📚 API Documentation

La documentation interactive complète est disponible à :
- **Swagger UI** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc

### Endpoints principaux

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/ingest/upload` | POST | Upload dataset |
| `/api/v1/mapping/save` | POST | Save mapping |
| `/api/v1/join/execute` | POST | Join datasets |
| `/api/v1/model/run_glm` | POST | Train GLM model |
| `/api/v1/pricing/build_tariff_table` | POST | Build tariff |
| `/api/v1/backtest/run` | POST | Run backtest |
| `/api/v1/quote` | POST | Get quote |

## 🧪 Tests

```bash
# Tous les tests
make test

# Tests spécifiques
docker-compose exec backend pytest tests/test_ingestion.py -v

# Coverage
docker-compose exec backend pytest --cov=app --cov-report=html
```

## 🛠️ Développement

### Backend

```bash
# Accéder au shell backend
make shell-backend

# Créer une migration
docker-compose exec backend alembic revision --autogenerate -m "description"

# Appliquer les migrations
make migrate
```

### Frontend

```bash
# Installer les dépendances
cd frontend
npm install

# Dev mode
npm run dev

# Build
npm run build
```

### Ajouter une nouvelle route API

1. Créer le endpoint dans `backend/app/api/`
2. Ajouter le schema Pydantic dans `backend/app/schemas/`
3. Implémenter le service dans `backend/app/services/`
4. Ajouter les tests dans `backend/tests/`

## 📄 License

Ce projet est la propriété d'Actuelia Afrique.

## 🤝 Support

Pour toute question ou support :
- Email : support@actuelia.com
- Documentation : http://localhost:8000/docs

## 🗺️ Roadmap

- [ ] Support de nouvelles familles de modèles (Tweedie)
- [ ] Interface de visualisation avancée
- [ ] Export automatique vers systèmes de souscription
- [ ] API de tarification temps réel
- [ ] Module de tarification vie
- [ ] Multi-tenancy

---

**Actuelia Afrique – Auto Pricing Suite v1.0.0**
