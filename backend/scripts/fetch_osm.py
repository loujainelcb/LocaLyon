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

# Rectangle GPS autour de Villeurbanne (Sud, Ouest, Nord, Est) — exécution ultra-rapide
BBOX = "45.753,4.856,45.793,4.918"

QUERY = f"""
[out:json][timeout:60];
(
  nwr["shop"~"greengrocer|farm|organic|cheese|bakery|butcher"]({BBOX});
  nwr["amenity"="marketplace"]({BBOX});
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
                props.get("postcode", "69100"),
                props.get("city", "Villeurbanne"),
            )
    except Exception:
        pass
    return "Adresse non renseignée", "69100", "Villeurbanne"


def normalize_element(el: dict) -> dict | None:
    tags = el.get("tags", {})
    nom = tags.get("name")

    lat = el.get("lat") or el.get("center", {}).get("lat")
    lon = el.get("lon") or el.get("center", {}).get("lon")

    if not nom or lat is None or lon is None:
        return None

    # Écarte les commerces situés juste de l'autre côté de la frontière (Lyon, Bron, Vaulx)
    ville_tag = tags.get("addr:city", "")
    if ville_tag and "villeurbanne" not in ville_tag.lower():
        return None

    shop_type = tags.get("shop")
    if tags.get("amenity") == "marketplace":
        categorie = "marche"
    else:
        categorie = CATEGORY_MAP.get(shop_type, "autre")

    is_bio = tags.get("organic") in ("yes", "only") or shop_type == "organic"

    rue = f"{tags.get('addr:housenumber', '')} {tags.get('addr:street', '')}".strip()
    code_postal = tags.get("addr:postcode", "69100")
    ville = ville_tag or "Villeurbanne"

    if not rue: rue, code_postal, ville = completer_adresse(lat, lon)

    services = []
    if tags.get("post_office") == "parcel_pickup" or "relais" in tags.get("description", "").lower():
        services.append("relais_colis")
    if tags.get("wheelchair") == "yes":
        services.append("acces_pmr")
    if categorie == "producteur":
        services.append("vente_directe")

    return {
        "id": f"osm_{el['id']}",
        "nom": nom,
        "categorie": categorie,
        "is_bio": is_bio,
        "description": tags.get("description") or f"Commerce de proximité ({categorie}) à {ville}.",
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
    print("Récupération des commerces de Villeurbanne via OpenStreetMap...")
    headers = {
        "User-Agent": "LocaLyon-INSA-StudentProject/1.0",
        "Accept": "application/json",
    }

    elements = None
    for url in OVERPASS_URLS:
        try:
            print(f"Tentative sur {url}...")
            response = requests.post(url, data={"data": QUERY}, headers=headers, timeout=45)
            response.raise_for_status()
            elements = response.json().get("elements", [])
            break
        except requests.RequestException as e:
            print(f"Serveur indisponible ({e}), passage au serveur suivant...")
            time.sleep(2)

    if elements is None:
        raise RuntimeError("Tous les serveurs OpenStreetMap sont temporairement surchargés. Réessaie dans 1 minute.")

    commerces = [
        item for el in elements if (item := normalize_element(el)) is not None
    ]

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(commerces, f, ensure_ascii=False, indent=2)

    print(f"Terminé : {len(commerces)} commerces enregistrés dans {OUTPUT_PATH}")

if __name__ == "__main__":
    main()