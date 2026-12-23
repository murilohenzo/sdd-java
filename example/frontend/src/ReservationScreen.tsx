import { useRef, useState, type SubmitEvent } from 'react';
import { parseQuantity } from './quantity';
import { ReservationOutcome } from './ReservationOutcome';
import { useReservation } from './useReservation';

const SKU = 'DEMO-1';

export function ReservationScreen() {
  const [quantityText, setQuantityText] = useState('');
  const [isQuantityInvalid, setIsQuantityInvalid] = useState(false);
  const quantityInput = useRef<HTMLInputElement>(null);
  const { state, reserve } = useReservation(SKU);
  const isSending = state.status === 'sending';

  async function handleSubmit(event: SubmitEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();

    if (isSending) {
      return;
    }

    const quantity = parseQuantity(quantityText);
    setIsQuantityInvalid(quantity === undefined);

    if (quantity === undefined) {
      quantityInput.current?.focus();
      return;
    }

    const outcome = await reserve(quantity);

    if (outcome.status === 'confirmed') {
      setQuantityText('');
    }
  }

  return (
    <main>
      <h1>Reservar estoque</h1>
      <p>
        Item: <strong>{SKU}</strong>
      </p>
      <form onSubmit={(event) => void handleSubmit(event)} aria-busy={isSending} noValidate>
        <label htmlFor="quantity">Quantidade</label>
        <input
          id="quantity"
          ref={quantityInput}
          type="text"
          inputMode="numeric"
          autoComplete="off"
          required
          value={quantityText}
          readOnly={isSending}
          aria-invalid={isQuantityInvalid}
          aria-describedby={isQuantityInvalid ? 'quantity-error' : undefined}
          onChange={(event) => {
            setQuantityText(event.target.value);
            setIsQuantityInvalid(false);
          }}
        />
        {isQuantityInvalid && (
          <p id="quantity-error" className="field-error">
            Informe um número inteiro de 1 a 2.147.483.647, só com algarismos.
          </p>
        )}
        {/* aria-disabled instead of disabled: a disabled button drops the keyboard focus. */}
        <button type="submit" aria-disabled={isSending}>
          Reservar
        </button>
      </form>
      <ReservationOutcome state={state} />
    </main>
  );
}
