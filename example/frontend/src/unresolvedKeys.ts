export type UnresolvedKeys = {
  keyFor: (sku: string, quantity: number) => string;
  forget: (sku: string, quantity: number) => void;
};

function itemName(sku: string, quantity: number): string {
  return `unresolved-reservation:${sku}:${quantity}`;
}

/** Runs a storage operation; a browser may block the storage or run out of quota. */
function tryStorage<T>(operation: () => T): T | undefined {
  try {
    return operation();
  } catch (error: unknown) {
    console.warn('Armazenamento da aba indisponível; a chave não resiste a recarregar a página.', error);
    return undefined;
  }
}

/**
 * Keeps one idempotency key per request whose outcome is still unknown, so another request in between does
 * not make resending the same quantity reserve twice. The tab storage extends that to a page reload.
 */
export function createUnresolvedKeys(): UnresolvedKeys {
  const keys = new Map<string, string>();

  return {
    keyFor(sku, quantity) {
      const name = itemName(sku, quantity);
      const key = keys.get(name) ?? tryStorage(() => sessionStorage.getItem(name)) ?? crypto.randomUUID();
      keys.set(name, key);
      tryStorage(() => sessionStorage.setItem(name, key));
      return key;
    },
    forget(sku, quantity) {
      const name = itemName(sku, quantity);
      keys.delete(name);
      tryStorage(() => sessionStorage.removeItem(name));
    },
  };
}
