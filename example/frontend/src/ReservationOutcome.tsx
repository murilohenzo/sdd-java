import type { RejectionCode } from './api/reservations';
import type { ReservationState } from './useReservation';

const REJECTION_REASON: Record<RejectionCode, string> = {
  INSUFFICIENT_STOCK: 'não há estoque suficiente. Tente uma quantidade menor.',
  SKU_NOT_FOUND: 'este item não existe no estoque.',
  INVALID_REQUEST: 'a API considerou o pedido inválido.',
  KEY_REUSED: 'o identificador do envio já pertence a outra reserva. Envie de novo.',
};

function formatUnits(quantity: number): string {
  return `${quantity.toLocaleString('pt-BR')} ${quantity === 1 ? 'unidade' : 'unidades'}`;
}

type ReservationOutcomeProps = {
  state: ReservationState;
};

export function ReservationOutcome({ state }: ReservationOutcomeProps) {
  return (
    <>
      {/* Always rendered: screen readers only announce changes to a live region that already exists. */}
      <div role="status">
        {state.status === 'sending' && <p>Enviando a reserva...</p>}
        {state.status === 'confirmed' && (
          <p className="outcome confirmed">
            {state.alreadyExisted ? 'Esta reserva já estava confirmada' : 'Reserva confirmada'}:{' '}
            {formatUnits(state.reservation.quantity)} de {state.reservation.sku}. Código: {state.reservation.id}
            {state.alreadyExisted && '. Nada foi reservado de novo; para reservar mais, envie outra vez.'}
          </p>
        )}
      </div>
      {state.status === 'rejected' && (
        <p role="alert" className="outcome rejected">
          Reserva de {formatUnits(state.quantity)} recusada: {REJECTION_REASON[state.code]}
        </p>
      )}
      {state.status === 'unknown' && (
        <p role="alert" className="outcome unknown">
          Não foi possível saber se a reserva de {formatUnits(state.quantity)} foi feita. Para não reservar em
          dobro, envie de novo a mesma quantidade nesta aba, sem fechar nem recarregar a página.
        </p>
      )}
    </>
  );
}
