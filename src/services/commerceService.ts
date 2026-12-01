import type { Commerce } from '../types/commerce';
import { MOCK_COMMERCES } from '../data/mockCommerces';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Point d'accès unique aux données des commerces.
 * Pour brancher une vraie base de données, il suffira de remplacer
 * le corps de cette fonction par un appel API, par exemple :
 *   const res = await fetch('/api/commerces');
 *   return res.json();
 */
export async function fetchCommerces(): Promise<Commerce[]> {
  const res = await fetch(`${API_URL}/api/commerces`);

  if (!res.ok) {
    throw new Error(`Erreur lors du chargement des commerces (${res.status})`);
  }

  const data = await res.json();

  // Adaptation des noms de champs Python -> React
  return data.commerces
    .filter((c: any) => c.latitude != null && c.longitude != null)
    .map((c: any): Commerce => ({
      id: String(c.id),
      name: c.nom,
      category: c.categorie as CategoryId,
      address: c.adresse_courte || 'Adresse non renseignée',
      position: {
        lat: Number(c.latitude),
        lng: Number(c.longitude),
      },
      description: c.is_bio ? 'Commerce certifié Bio' : undefined,
  }));
}


