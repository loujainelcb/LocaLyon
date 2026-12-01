# Nos futures routes API

import json
import math
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/api/commerces", tags=["Commerces"])
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "commerce.json"


def load_commerces() -> list[dict]:
    if not DATA_PATH.exists():
        return []
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


@router.get("")
def get_commerces(
    categorie: Optional[str] = Query(None),
    bio: Optional[bool] = Query(None),
    service: Optional[str] = Query(None),
    lat: Optional[float] = Query(None),
    lon: Optional[float] = Query(None),
    rayon: Optional[float] = Query(None),
):
    commerces = load_commerces()
    resultats = []

    for c in commerces:
        if categorie and c.get("categorie") != categorie:
            continue
        if bio is True and not c.get("is_bio"):
            continue
        if service and service not in c.get("services", []):
            continue

        loc = c.get("localisation", {})
        c_lat, c_lon = loc.get("latitude"), loc.get("longitude")

        if lat is not None and lon is not None and rayon is not None:
            if c_lat is None or c_lon is None:
                continue
            if haversine_km(lat, lon, c_lat, c_lon) > rayon:
                continue

        adresse_courte = f"{loc.get('adresse', '')}, {loc.get('code_postal', '')} {loc.get('ville', '')}".strip(", ")
        resultats.append({
            "id": c["id"],
            "nom": c["nom"],
            "categorie": c["categorie"],
            "is_bio": c["is_bio"],
            "latitude": c_lat,
            "longitude": c_lon,
            "adresse_courte": adresse_courte,
        })

    return {"total": len(resultats), "commerces": resultats}


@router.get("/{commerce_id}")
def get_commerce_detail(commerce_id: str):
    commerces = load_commerces()
    for c in commerces:
        if c["id"] == commerce_id:
            return c
    return JSONResponse(status_code=404, content={"erreur": "Commerce introuvable", "code": 404})