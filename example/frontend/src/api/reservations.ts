export type Reservation = {
  id: string;
  sku: string;
  quantity: number;
};

export type ReservationRequest = {
  key: string;
  sku: string;
  quantity: number;
};

const REJECTION_CODES = ['INVALID_REQUEST', 'SKU_NOT_FOUND', 'KEY_REUSED', 'INSUFFICIENT_STOCK'] as const;

export type RejectionCode = (typeof REJECTION_CODES)[number];

export type ReservationAnswer =
  | { status: 'confirmed'; reservation: Reservation }
  | { status: 'rejected'; code: RejectionCode };

const TIMEOUT_IN_MS = 10_000;

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null;
}

function isReservation(value: unknown): value is Reservation {
  return (
    isRecord(value) &&
    typeof value.id === 'string' &&
    typeof value.sku === 'string' &&
    typeof value.quantity === 'number'
  );
}

/** Sends the reservation. Throws when the answer does not tell whether it was made. */
export async function postReservation({ key, sku, quantity }: ReservationRequest): Promise<ReservationAnswer> {
  const response = await fetch('/reservations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Idempotency-Key': key },
    body: JSON.stringify({ sku, quantity }),
    signal: AbortSignal.timeout(TIMEOUT_IN_MS),
  });
  const body: unknown = await response.json();

  if (response.ok && isReservation(body)) {
    return { status: 'confirmed', reservation: body };
  }

  const code = isRecord(body) ? REJECTION_CODES.find((known) => known === body.code) : undefined;

  if (response.ok || code === undefined) {
    throw new Error(`Resposta inesperada da API de reservas: HTTP ${response.status}`);
  }

  return { status: 'rejected', code };
}
