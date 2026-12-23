const MAX_QUANTITY = 2_147_483_647;

/** Reads a quantity the API accepts: a positive 32-bit integer. */
export function parseQuantity(text: string): number | undefined {
  if (!/^\d+$/.test(text)) {
    return undefined;
  }

  const quantity = Number(text);
  return quantity >= 1 && quantity <= MAX_QUANTITY ? quantity : undefined;
}
