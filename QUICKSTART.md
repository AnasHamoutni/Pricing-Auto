# Démarrage rapide - Actuelia Auto Pricing Suite

## 🚀 Lancer l'application en 3 minutes

### 1. Démarrer les services

```bash
cd /home/user/Pricing-Auto

# Copier l'environnement (si pas déjà fait)
cp .env.example .env

# Build et démarrer
make up
```

Patientez 1-2 minutes le temps que tous les services démarrent.

### 2. Vérifier que tout fonctionne

Ouvrez votre navigateur :

- **Frontend** : http://localhost:5173
- **API Docs** : http://localhost:8000/docs
- **Flower (Celery)** : http://localhost:5555

### 3. Générer des données synthétiques

```bash
make seed
```

Cela crée :
- `/data/synthetic/primes_sample.parquet` (10,000 lignes)
- `/data/synthetic/sinistres_sample.parquet` (2,000 lignes)

### 4. Premier workflow dans l'UI

1. **Accédez à** http://localhost:5173

2. **Ingestion** :
   - Cliquez sur "Ingestion"
   - Upload `primes_sample.csv` (type: Primes)
   - Upload `sinistres_sample.csv` (type: Sinistres)

3. **Mapping** :
   - Créez un mapping pour chaque dataset
   - Les champs sont déjà alignés pour la démo

4. **Jointure** :
   - Joignez les deux datasets
   - Clé de jointure : `numero_police`

5. **Modélisation** :
   - Lancez un modèle de fréquence (Poisson)
   - Variables : zone, usage, age_conducteur

6. **Tarification** :
   - Construisez une table tarifaire
   - Chargements : frais=15%, commissions=12%, marge=10%, taxes=14%

7. **Backtesting** :
   - Lancez un backtest
   - Période : 2022-2023

## 📊 Tester l'API directement

### Via Swagger UI

http://localhost:8000/docs - Interface interactive

### Via curl

```bash
# Health check
curl http://localhost:8000/health

# Liste des datasets
curl http://localhost:8000/api/v1/ingest/datasets

# Devis rapide (exemple)
curl -X POST http://localhost:8000/api/v1/quote \
  -H "Content-Type: application/json" \
  -d '{
    "risk_features": {
      "zone": "Zone_1",
      "usage": "Privé",
      "energie": "Diesel",
      "age_vehicule": 3,
      "age_conducteur": 35,
      "bonus_malus": 0.8
    },
    "guarantees": ["RC", "Collision"]
  }'
```

## 🧪 Lancer les tests

```bash
make test
```

## 📓 Notebook de démo

```bash
# Lancer Jupyter depuis le container backend
docker-compose exec backend jupyter notebook --ip=0.0.0.0 --allow-root

# Ouvrir : notebooks/demo_pipeline.ipynb
```

## 🛑 Arrêter les services

```bash
make down
```

## 🧹 Nettoyer complètement

```bash
make clean
```

Cela supprime tous les conteneurs et volumes.

## ⚙️ Commandes utiles

```bash
# Voir les logs
make logs

# Logs d'un service spécifique
docker-compose logs -f backend

# Shell backend
make shell-backend

# Shell PostgreSQL
make shell-db

# Redémarrer
make restart
```

## 📚 Prochaines étapes

1. Lire le [README.md](README.md) complet
2. Consulter la [documentation API](docs/API.md)
3. Comprendre l'[architecture](docs/ARCHITECTURE.md)
4. Uploader vos propres données

## 🆘 Problèmes courants

### Port déjà utilisé

Si le port 5173, 8000, ou 5432 est déjà utilisé :

```bash
# Trouver le processus
lsof -i :5173
lsof -i :8000

# Tuer le processus
kill -9 <PID>
```

Ou modifier les ports dans `docker-compose.yml`

### Erreur de mémoire Docker

Augmentez la mémoire allouée à Docker (Settings → Resources → Memory) à 8GB minimum.

### Frontend ne se connecte pas au backend

Vérifiez le fichier `.env` :
```
VITE_API_BASE_URL=http://localhost:8000/api/v1
CORS_ORIGINS=http://localhost:5173
```

## ✅ Checklist de démarrage

- [ ] Docker est installé et en cours d'exécution
- [ ] `make up` a réussi
- [ ] http://localhost:5173 affiche l'interface
- [ ] http://localhost:8000/docs affiche Swagger
- [ ] `make seed` a généré les données
- [ ] Upload de fichiers fonctionne dans l'UI

**Vous êtes prêt ! 🎉**
