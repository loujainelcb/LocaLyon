# Contrat d'Interface API — LocaLyon

Ce document définit le format d'échange des données entre le Frontend (carte interactive) et le Backend.

- **URL de base (local) :** `http://localhost:3000/api`
- **Format des échanges :** `application/json` (UTF-8)

---

## 1. Récupérer la liste des commerces (pour les marqueurs de la carte)

Renvoie une version allégée des commerces correspondant aux filtres afin d'optimiser le temps de chargement de la carte.

- **Endpoint :** `GET /api/commerces`
- **Paramètres de requête (Query Params — tous optionnels) :**
  - `categorie` (string) : Filtrer par type (`primeur`, `producteur`, `epicerie_vrac`, `fromagerie`, `boulangerie`, `marche`)
  - `bio` (boolean) : `true` pour afficher uniquement les commerces proposant du bio
  - `service` (string) : Filtrer par service (`relais_colis`, `consigne`, `vente_directe`, `commande_en_ligne`)
  - `lat` & `lon` (float) + `rayon` (float, en km) : Filtrer autour d'une position GPS (ex: `?lat=45.7640&lon=4.8357&rayon=2`)

### Exemple de requête
`GET /api/commerces?categorie=primeur&bio=true`

### Réponse (`200 OK`)
```json
{
  "total": 2,
  "commerces": [
    {
      "id": "osm_123456",
      "nom": "Le Panier des Canuts",
      "categorie": "primeur",
      "is_bio": true,
      "latitude": 45.7745,
      "longitude": 4.8321,
      "adresse_courte": "14 Grande Rue de la Croix-Rousse, 69004 Lyon"
    },
    {
      "id": "ab_987654",
      "nom": "La Ferme des Monts d'Or",
      "categorie": "producteur",
      "is_bio": true,
      "latitude": 45.8120,
      "longitude": 4.8015,
      "adresse_courte": "Route de Saint-Cyr, 69450 Saint-Cyr-au-Mont-d'Or"
    }
  ]
}
```
---

## 2. Récupérer la fiche détaillée d'un commerce (clic sur un marqueur)
Renvoie toutes les informations complètes à afficher dans le panneau latéral droit.

- **Endpoint :** `GET /api/commerces/:id`
- **Paramètre d'URL :** `id`(identifiant unique du commerce)


### Exemple de requête
`GET /api/commerces/osm_123456`


### Réponse (`200 OK`)

```json
{
  "id": "osm_123456",
  "nom": "Le Panier des Canuts",
  "categorie": "primeur",
  "is_bio": true,
  "description": "Primeur indépendant proposant des fruits et légumes de saison issus de producteurs du Rhône et de l'Isère.",
  "localisation": {
    "adresse": "14 Grande Rue de la Croix-Rousse",
    "code_postal": "69004",
    "ville": "Lyon",
    "latitude": 45.7745,
    "longitude": 4.8321,
    "lien_google_maps": "[https://www.google.com/maps/search/?api=1&query=45.7745,4.8321](https://www.google.com/maps/search/?api=1&query=45.7745,4.8321)"
  },
  "horaires": {
    "lundi": "Fermé",
    "mardi": "08:30 - 19:30",
    "mercredi": "08:30 - 19:30",
    "jeudi": "08:30 - 19:30",
    "vendredi": "08:30 - 20:00",
    "samedi": "08:30 - 19:30",
    "dimanche": "09:00 - 13:00"
  },
  "produits": [
    "Fruits de saison",
    "Légumes locaux",
    "Œufs fermiers",
    "Jus artisanaux"
  ],
  "services": [
    "relais_colis",
    "consigne"
  ],
  "contact": {
    "telephone": "04 78 00 00 00",
    "site_web": "[https://exemple-panier-canuts.fr](https://exemple-panier-canuts.fr)"
  },
  "source_donnee": "OpenStreetMap & Vérification terrain",
  "derniere_maj": "2026-11-20"
}
```

### Réponse si l'ID n'existe pas (404 Not Found)

```json
{
  "erreur": "Commerce introuvable",
  "code": 404
}

```

---

## 3. Nomenclature officielle des tags (Filtres)

Pour garantir la cohérence entre le Frontend et la base de données, seules ces valeurs normalisées sont utilisées :

- **categorie :** primeur | producteur | epicerie_vrac | fromagerie | boulangerie | boucherie | marche | autre

- **services :** relais_colis | consigne | vente_directe | commande_en_ligne | acces_pmr