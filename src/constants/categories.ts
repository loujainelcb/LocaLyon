import type { Category, CategoryId } from '../types/commerce';

export const CATEGORIES: Category[] = [
  { id: 'boucherie', label: 'Boucherie', color: '#b5532f', icon: '🥩' },
  { id: 'boulangerie', label: 'Boulangerie', color: '#c27d1f', icon: '🥖' },
  { id: 'fromagerie', label: 'Fromagerie', color: '#d9a441', icon: '🧀' },
  { id: 'marche', label: 'Marché', color: '#4f8a5b', icon: '🧺' },
  { id: 'primeur', label: 'Primeur', color: '#6b8f47', icon: '🥕' },
  { id: 'producteur', label: 'Producteur', color: '#8a5a3b', icon: '🚜' },
];

const CATEGORY_BY_ID = new Map(CATEGORIES.map((c) => [c.id, c]));

export function getCategory(id: CategoryId): Category {
  const category = CATEGORY_BY_ID.get(id);
  if (!category) throw new Error(`Catégorie inconnue : ${id}`);
  return category;
}
