import { useState } from 'react';
import { postReservation, type RejectionCode, type Reservation } from './api/reservations';
import { createUnresolvedKeys } from './unresolvedKeys';

export type ReservationState =
  | { status: 'idle' }
  | { status: 'sending' }
  | { status: 'confirmed'; reservation: Reservation; alreadyExisted: boolean }
  | { status: 'rejected'; code: RejectionCode; quantity: number }
  | { status: 'unknown'; quantity: number };

type UseReservation = {
  state: ReservationState;
  reserve: (quantity: number) => Promise<ReservationState>;
};

export function useReservation(sku: string): UseReservation {
  const [state, setState] = useState<ReservationState>({ status: 'idle' });
  const [unresolvedKeys] = useState(createUnresolvedKeys);

  async function send(quantity: number): Promise<ReservationState> {
    const key = unresolvedKeys.keyFor(sku, quantity);

    try {
      const answer = await postReservation({ key, sku, quantity });
      unresolvedKeys.forget(sku, quantity);
      return answer.status === 'confirmed' ? answer : { ...answer, quantity };
    } catch (error: unknown) {
      console.error('Resultado da reserva desconhecido.', error);
      return { status: 'unknown', quantity };
    }
  }

  async function reserve(quantity: number): Promise<ReservationState> {
    setState({ status: 'sending' });
    const outcome = await send(quantity);
    setState(outcome);
    return outcome;
  }

  return { state, reserve };
}
