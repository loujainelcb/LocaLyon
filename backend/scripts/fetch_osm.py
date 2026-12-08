from __future__ import annotations
import json
import time
from datetime import date
from pathlib import Path
import requests

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "commerce.json"

# 69123 = Lyon (tous arrondissements), 69266 = Villeurbanne
QUERY = """
[out:json][timeout:90];
(
  area["ref:INSEE"="69123"];
  area["ref:INSEE"="69266"];
)->.searchArea;
(
  node["shop"~"bakery|butcher|greengrocer|cheese|farm|organic"](area.searchArea);
  way["shop"~"bakery|butcher|greengrocer|cheese|farm|organic"](area.searchArea);
  node["amenity"="marketplace"](area.searchArea);
  way["amenity"="marketplace"](area.searchArea);
);
out center;
"""

CATEGORY_MAP = {
    "greengrocer": "primeur",
    "farm": "producteur",
    "organic": "epicerie_vrac",
    "cheese": "fromagerie",
    "bakery": "boulangerie",
    "butcher": "boucherie",
}


def completer_adresse(lat: float, lon: float) -> tuple[str, str, str]:
    try:
        url = f"https://api-adresse.data.gouv.fr/reverse/?lon={lon}&lat={lat}"
        r = requests.get(url, timeout=5)
        features = r.json().get("features", [])
        if features:
            props = features[0]["properties"]
            return (
                props.get("name", "Adresse non renseignée"),
                props.get("postcode", ""),
                props.get("city", ""),
            )
    except Exception:
        pass
    return "Adresse non renseignée", "", ""


def normalize_element(el: dict) -> dict | None:
    tags = el.get("tags", {})
    nom = tags.get("name")

    lat = el.get("lat") or el.get("center", {}).get("lat")
    lon = el.get("lon") or el.get("center", {}).get("lon")

    if not nom or lat is None or lon is None:
        return None

    # Accepte uniquement Lyon et Villeurbanne si la ville est précisée
    ville_tag = tags.get("addr:city", "")
    if ville_tag and not any(v in ville_tag.lower() for v in ("lyon", "villeurbanne")):
        return None

    shop_type = tags.get("shop")
    if tags.get("amenity") == "marketplace":
        categorie = "marche"
    else:
        categorie = CATEGORY_MAP.get(shop_type, "autre")

    is_bio = tags.get("organic") in ("yes", "only") or shop_type == "organic"

    rue = f"{tags.get('addr:housenumber', '')} {tags.get('addr:street', '')}".strip()
    code_postal = tags.get("addr:postcode", "")
    ville = tags.get("addr:city", "")

    if not rue or not code_postal or not ville:
        rue_api, cp_api, ville_api = completer_adresse(lat, lon)
        rue = rue or rue_api
        code_postal = code_postal or cp_api
        ville = ville or ville_api

    services = []
    if tags.get("post_office") == "parcel_pickup" or "relais" in tags.get("description", "").lower():
        services.append("relais_colis")
    if tags.get("wheelchair") == "yes":
        services.append("acces_pmr")
    if categorie == "producteur":
        services.append("vente_directe")

    lieu_desc = f" à {ville}" if ville else ""

    return {
        "id": f"osm_{el['id']}",
        "nom": nom,
        "categorie": categorie,
        "is_bio": is_bio,
        "description": tags.get("description") or f"Commerce de proximité ({categorie}){lieu_desc}.",
        "localisation": {
            "adresse": rue or "Adresse non renseignée",
            "code_postal": code_postal,
            "ville": ville,
            "latitude": lat,
            "longitude": lon,
            "lien_google_maps": f"https://www.google.com/maps/search/?api=1&query={lat},{lon}",
        },
        "horaires": tags.get("opening_hours", "Horaires non renseignés"),
        "produits": [categorie.replace("_", " ").capitalize()],
        "services": services,
        "contact": {
            "telephone": tags.get("phone") or tags.get("contact:phone"),
            "site_web": tags.get("website") or tags.get("contact:website"),
        },
        "source_donnee": "OpenStreetMap",
        "derniere_maj": str(date.today()),
    }


def main():
    print("Récupération des commerces de Lyon et Villeurbanne via OpenStreetMap...")
    headers = {
        "User-Agent": "LocaLyon-INSA-StudentProject/1.0",
        "Accept": "application/json",
    }

    elements = None
    for url in OVERPASS_URLS:
        try:
            print(f"Tentative sur {url}...")
            response = requests.post(url, data={"data": QUERY}, headers=headers, timeout=90)
            response.raise_for_status()
            elements = response.json().get("elements", [])
            break
        except requests.RequestException as e:
            print(f"Serveur indisponible ({e}), passage au serveur suivant...")
            time.sleep(2)

    if elements is None:
        raise RuntimeError("Tous les serveurs OpenStreetMap sont temporairement surchargés. Réessaie dans 1 minute.")

    print(f"{len(elements)} éléments bruts récupérés, nettoyage et géocodage en cours...")
    commerces = [
        item for el in elements if (item := normalize_element(el)) is not None
    ]

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(commerces, f, ensure_ascii=False, indent=2)

    print(f"Terminé : {len(commerces)} commerces enregistrés dans {OUTPUT_PATH}")


if __name__ == "__main__":
    main()