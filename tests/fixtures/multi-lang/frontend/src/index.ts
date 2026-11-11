/**
 * Multi-language fixture frontend entry point.
 */
export interface Item {
  id: string;
  name: string;
  price: number;
}

export async function fetchItem(itemId: string): Promise<Item> {
  const response = await fetch(`/items/${itemId}`);
  if (!response.ok) {
    throw new Error(`Failed to fetch item: ${response.statusText}`);
  }
  return response.json();
}
