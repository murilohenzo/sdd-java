// One idempotency key per request whose outcome is still unknown. Kept in the tab session, so neither
// another request nor a page reload makes resending the same quantity reserve twice.
function itemName(sku: string, quantity: number): string {
  return `unresolved-reservation:${sku}:${quantity}`;
}

export function keyFor(sku: string, quantity: number): string {
  const name = itemName(sku, quantity);
  const key = sessionStorage.getItem(name) ?? crypto.randomUUID();
  sessionStorage.setItem(name, key);
  return key;
}

export function forgetKey(sku: string, quantity: number): void {
  sessionStorage.removeItem(itemName(sku, quantity));
}
