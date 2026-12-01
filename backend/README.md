# Backend — LocaLyon

API REST développée avec **FastAPI** permettant de recenser, filtrer et consulter les commerces de proximité et producteurs locaux (périmètre pilote : **Villeurbanne — 69100**).

## Structure du dossier

```text
backend/
├── data/
│   └── commerce.json       # Base de données JSON des commerces
├── routes/
│   └── commerce.py         # Routes et filtres de l'API (/api/commerces)
├── scripts/
│   └── fetch_osm.py        # Script d'extraction depuis OpenStreetMap (Overpass API)
├── main.py                 # Point d'entrée du serveur FastAPI
├── requirements.txt        # Dépendances Python
└── .env.example            # Modèle de variables d'environnement
```

## Installation et lancement en local

1. **Se placer dans le dossier `backend/` et activer l'environnement virtuel :**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Installer les dépendances :**
   ```bash
   pip install -r requirements.txt
   ```

3. **Mettre à jour les données depuis OpenStreetMap *(optionnel si `commerce.json` est déjà rempli)* :**
   ```bash
   python3 scripts/fetch_osm.py
   ```

4. **Démarrer le serveur API :**
   ```bash
   uvicorn main:app --reload --port 3000
   ```

Le serveur est accessible sur `http://127.0.0.1:3000` et la documentation interactive sur `http://127.0.0.1:3000/docs`.

## Endpoints principaux

Le format détaillé des requêtes et réponses est défini dans le fichier `API_CONTRAT.md` à la racine du dépôt.

* `GET /` : Vérification de l'état du serveur.
* `GET /api/commerces` : Liste des commerces (filtres : `categorie`, `bio`, `service`, `lat`, `lon`, `rayon`).
* `GET /api/commerces/{id}` : Fiche détaillée d'un commerce.