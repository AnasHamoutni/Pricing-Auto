# Architecture - Actuelia Auto Pricing Suite

## Vue d'ensemble

L'application suit une architecture **microservices** avec :

- **Frontend** : SPA React servant d'interface utilisateur
- **Backend API** : FastAPI exposant une API REST
- **Worker Pool** : Celery workers pour tâches longues (GLM)
- **Database** : PostgreSQL pour persistence
- **Cache/Queue** : Redis pour Celery et cache

## Diagramme de flux

```
┌─────────────┐
│   Frontend  │ (React + Vite)
│  localhost: │
│    5173     │
└──────┬──────┘
       │ HTTP/REST
       ▼
┌─────────────┐
│  Backend    │ (FastAPI)
│  API        │
│  localhost: │
│    8000     │
└──────┬──────┘
       │
       ├─────────► PostgreSQL (Data)
       │
       ├─────────► Redis (Queue)
       │              │
       │              ▼
       │         ┌──────────┐
       │         │  Celery  │
       │         │  Workers │
       │         └──────────┘
       │
       └─────────► DuckDB (Analytics)
```

## Composants

### Frontend (React + TypeScript)

**Responsabilités** :
- Interface utilisateur
- Validation côté client
- Gestion d'état (React Query)
- Routing (React Router)

**Technologies** :
- React 18
- TypeScript
- Tailwind CSS + shadcn/ui
- TanStack Query
- Axios

### Backend (FastAPI)

**Responsabilités** :
- Exposition API REST
- Validation (Pydantic)
- Orchestration des services
- Authentification (futur)

**Structure** :
```
app/
├── api/          # Endpoints
├── models/       # SQLAlchemy ORM
├── schemas/      # Pydantic validation
├── services/     # Business logic
├── tasks/        # Celery tasks
└── core/         # Config
```

### Services métier

#### DataIngestionService
- Lecture multi-formats (CSV, Parquet, SAS)
- Profiling automatique
- Preview de données

#### MappingService
- Validation de mapping
- Application de transformations
- Export de données mappées

#### JoinService
- Jointure Primes × Sinistres
- Préparation pour modélisation
- Encodage, binning, split train/test

#### GLMService
- Entraînement modèles fréquence/sévérité
- Cross-validation
- Diagnostics (résidus, VIF)

#### PricingService
- Construction de tables tarifaires
- Application des chargements
- Calcul de devis

#### BacktestService
- Comparaison avant/après
- Rapports PDF/Excel

### Celery Workers

**Tâches asynchrones** :
- Entraînement de modèles GLM (longue durée)
- Backtesting sur gros volumes
- Génération de rapports

**Configuration** :
- 4 workers par défaut
- Timeout : 1 heure
- Monitoring via Flower (port 5555)

### Base de données

**PostgreSQL** :
- Tables métier (datasets, mappings, models, tariffs)
- Versioning et audit
- ACID compliance

**DuckDB** :
- Analyse locale de gros fichiers
- Aggregations rapides
- Pas de persistence (fichiers temporaires)

## Flux de données

### 1. Ingestion → Modélisation

```
Upload CSV/Parquet
    ↓
Profiling (DuckDB)
    ↓
Stockage metadata (PostgreSQL)
    ↓
Mapping (Polars)
    ↓
Join Primes × Sinistres
    ↓
Préparation (encoding, binning)
    ↓
GLM Training (Celery task)
    ↓
Model artifacts (filesystem + DB)
```

### 2. Tarification → Devis

```
Model coefficients
    ↓
Application loadings
    ↓
Tariff table (Parquet)
    ↓
API quotation
    ↓
Prime commerciale
```

## Sécurité

### Actuel (v1.0)
- CORS configuré (localhost:5173)
- Validation Pydantic
- SQL injection protection (SQLAlchemy ORM)

### Future (v2.0)
- JWT authentication
- RBAC (rôles utilisateurs)
- Encryption at rest
- Audit logs

## Performance

### Optimisations

1. **Traitement de données** :
   - Polars (vs Pandas) : 5-10x plus rapide
   - DuckDB pour aggregations
   - Streaming pour gros fichiers

2. **API** :
   - Async endpoints (FastAPI)
   - Connection pooling (SQLAlchemy)
   - Cache Redis (futur)

3. **Frontend** :
   - Code splitting (Vite)
   - React Query cache
   - Lazy loading

### Scalabilité

**Horizontale** :
- Celery workers (scale out)
- Backend API (load balancer)
- Frontend (CDN)

**Verticale** :
- PostgreSQL (sharding futur)
- DuckDB (in-memory analytics)

## Monitoring

### Logs

- Backend : stdout (Docker logs)
- Celery : Flower UI
- PostgreSQL : pg_stat

### Métriques (futur)

- Prometheus + Grafana
- Request latency
- Task duration
- DB query performance

## Déploiement

### Local (dev)

```bash
docker-compose up
```

### Production (futur)

- Kubernetes manifests
- Helm charts
- CI/CD (GitHub Actions)
- Blue/green deployment
