# Loca'Lyon

Application web cartographique permettant de découvrir et filtrer les commerces alimentaires locaux à Lyon (boucheries, boulangeries, fromageries, marchés, primeurs et producteurs) à partir des données OpenStreetMap.

---

## Prérequis

Avant de lancer le projet, assurez-vous d'avoir installé sur votre machine :
- **Python** (version 3.8 ou supérieure)
- **Node.js** (version 18 ou supérieure, incluant `npm`)

---

## Installation et lancement en local

Le projet est composé d'un **backend FastAPI** (Python) et d'un **frontend React + TypeScript** (Vite). Les deux serveurs doivent tourner en parallèle dans **deux fenêtres de Terminal distinctes**.

### 1. Lancer le Backend (API FastAPI)

Depuis la racine du projet (`LocaLyon`), ouvrez un premier Terminal et placez-vous dans le dossier `backend` :

```bash
cd backend
```

*(Optionnel mais recommandé)* Créez et activez un environnement virtuel :

```bash
python3 -m venv venv
source venv/bin/activate        # Sur macOS / Linux
# venv\Scripts\activate         # Sur Windows
```

Installez les dépendances Python puis démarrez le serveur :

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

- **API disponible sur :** `http://127.0.0.1:8000`
- **Documentation interactive (Swagger) :** `http://127.0.0.1:8000/docs`

---

### 2. Lancer le Frontend (React / Vite)

Ouvrez un **second Terminal** à la racine du projet (`LocaLyon`), installez les paquets Node.js et lancez le serveur de développement :

```bash
npm install
npm run dev
```

- **Application accessible sur :** `http://localhost:5173`

---

## Architecture du projet

```text
LocaLyon/
├── backend/                  # API REST FastAPI (Python)
│   ├── data/
│   │   └── commerce.json     # Base de données des commerces extraits d'OSM
│   ├── routes/
│   │   └── commerce.py       # Endpoints /api/commerces et /api/commerces/{id}
│   ├── scripts/
│   │   └── fetch_osm.py      # Script de récupération des données OpenStreetMap
│   ├── main.py               # Point d'entrée de l'application FastAPI + CORS
│   └── requirements.txt      # Dépendances Python
├── public/                   # Fichiers statiques (favicon.svg)
├── src/                      # Application Frontend (React + TypeScript + Vite)
│   ├── components/           # Composants UI (Carte, Marqueurs, Barre de recherche, Filtres)
│   ├── constants/            # Configuration de la carte et des catégories
│   ├── hooks/                # Hooks React (chargement et filtrage des commerces)
│   ├── services/             # Appels vers l'API backend
│   └── types/                # Interfaces TypeScript
├── API_CONTRAT.md            # Spécification des routes et formats JSON de l'API
└── package.json              # Dépendances et scripts Frontend
```

---

## Fonctionnalités principales

- **Carte interactive** centrée sur Lyon affichant l'ensemble des commerces géolocalisés.
- **Filtrage par catégorie** : Boucherie, Boulangerie, Fromagerie, Marché, Primeur, Producteur.
- **Recherche textuelle** en temps réel par nom ou adresse.