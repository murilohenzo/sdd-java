import '@testing-library/jest-dom/vitest';
import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { ReservationScreen } from './ReservationScreen';

const RESERVATION_ID = '3f0c1f5e-6a55-4d0e-9a53-0f6f6f1c2b7a';

const fetchMock = vi.fn<typeof fetch>();

beforeEach(() => {
  fetchMock.mockReset();
  sessionStorage.clear();
  vi.spyOn(console, 'error').mockImplementation(() => {});
  vi.stubGlobal('fetch', fetchMock);
  render(<ReservationScreen />);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

function confirmation(quantity: number, status = 201): Response {
  return Response.json({ id: RESERVATION_ID, sku: 'DEMO-1', quantity }, { status });
}

function rejection(status: number, code: string): Response {
  return Response.json({ code }, { status });
}

function quantityField(): HTMLElement {
  return screen.getByRole('textbox', { name: 'Quantidade' });
}

async function submit(quantity: string): Promise<void> {
  const user = userEvent.setup();
  await user.clear(quantityField());
  if (quantity !== '') {
    await user.type(quantityField(), quantity);
  }
  await user.click(screen.getByRole('button', { name: 'Reservar' }));
}

function sentKeys(): (string | null)[] {
  return fetchMock.mock.calls.map(([, init]) => new Headers(init?.headers).get('Idempotency-Key'));
}

describe('tela-reserva/TC-01 — CA-01: confirmação', () => {
  it('envia o contrato, mostra a reserva devolvida pela API e limpa o campo', async () => {
    // The API answer differs from the typed value to prove which one the screen shows.
    fetchMock.mockResolvedValue(confirmation(4));

    await submit('3');

    const status = await screen.findByText(/Reserva confirmada/);
    expect(status).toHaveTextContent(`4 unidades de DEMO-1. Código: ${RESERVATION_ID}`);
    expect(screen.getByRole('status')).toContainElement(status);
    expect(quantityField()).toHaveValue('');
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe('/reservations');
    expect(init?.method).toBe('POST');
    expect(new Headers(init?.headers).get('Content-Type')).toBe('application/json');
    expect(init?.body).toBe('{"sku":"DEMO-1","quantity":3}');
    expect(sentKeys()[0]).toMatch(/^[A-Za-z0-9_-]{1,64}$/);
  });

  it('trata o replay 200 como confirmação', async () => {
    fetchMock.mockResolvedValue(confirmation(1, 200));

    await submit('1');

    expect(await screen.findByText(/Esta reserva já estava confirmada: 1 unidade de DEMO-1/)).toBeInTheDocument();
  });
});

describe('tela-reserva/TC-02 — CA-02: motivo da recusa', () => {
  it.each([
    [409, 'INSUFFICIENT_STOCK', /não há estoque suficiente/],
    [404, 'SKU_NOT_FOUND', /este item não existe no estoque/],
    [400, 'INVALID_REQUEST', /a API considerou o pedido inválido/],
    [409, 'KEY_REUSED', /já pertence a outra reserva/],
  ])('HTTP %i %s explica o motivo e preserva a quantidade', async (status, code, reason) => {
    fetchMock.mockResolvedValue(rejection(status, code));

    await submit('11');

    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent(/Reserva de 11 unidades recusada/);
    expect(alert).toHaveTextContent(reason);
    expect(quantityField()).toHaveValue('11');
    expect(screen.queryByText(/Reserva confirmada/)).not.toBeInTheDocument();
  });
});

describe('tela-reserva/TC-03 — CA-03: quantidade inválida', () => {
  it.each(['', '0', '-1', '1.5', '1,5', '1e3', ' 1 ', 'dez', '2147483648'])(
    'recusa "%s" no campo, sem chamar a API',
    async (quantity) => {
      await submit(quantity);

      expect(quantityField()).toHaveAttribute('aria-invalid', 'true');
      expect(quantityField()).toHaveAccessibleDescription(/número inteiro de 1 a 2.147.483.647/);
      expect(quantityField()).toHaveFocus();
      expect(fetchMock).not.toHaveBeenCalled();
    },
  );

  it.each([
    ['1', 1],
    ['2147483647', 2_147_483_647],
  ])('aceita o limite %s', async (text, quantity) => {
    fetchMock.mockResolvedValue(confirmation(quantity));

    await submit(text);

    expect(await screen.findByText(/Reserva confirmada/)).toBeInTheDocument();
    expect(fetchMock.mock.calls[0][1]?.body).toBe(`{"sku":"DEMO-1","quantity":${quantity}}`);
    expect(quantityField()).toHaveAttribute('aria-invalid', 'false');
  });
});

describe('tela-reserva/TC-04 — CA-04: resultado desconhecido', () => {
  it.each<[string, () => Promise<Response>]>([
    ['falha de rede', () => Promise.reject(new TypeError('Failed to fetch'))],
    ['tempo esgotado', () => Promise.reject(new DOMException('timed out', 'TimeoutError'))],
    ['erro 500 sem JSON', () => Promise.resolve(new Response('', { status: 500 }))],
    ['código desconhecido', () => Promise.resolve(rejection(422, 'OTHER'))],
    ['confirmação fora do contrato', () => Promise.resolve(Response.json({ id: 1 }, { status: 201 }))],
    ['confirmação sem código', () => Promise.resolve(Response.json({ id: '', sku: 'DEMO-1', quantity: 3 }, { status: 201 }))],
    ['confirmação com quantidade inválida', () => Promise.resolve(confirmation(-1))],
  ])('%s: avisa a incerteza e repete a mesma chave no reenvio', async (_scenario, answer) => {
    fetchMock.mockImplementationOnce(answer).mockResolvedValueOnce(confirmation(3, 200));

    await submit('3');

    expect(await screen.findByRole('alert')).toHaveTextContent(/Não foi possível saber se a reserva de 3 unidades/);
    expect(quantityField()).toHaveValue('3');

    await submit('3');

    expect(await screen.findByText(/já estava confirmada/)).toBeInTheDocument();
    const [first, second] = sentKeys();
    expect(second).toBe(first);
  });

  it('repete a chave do envio incerto mesmo depois de outra quantidade ter resposta', async () => {
    fetchMock
      .mockRejectedValueOnce(new TypeError('Failed to fetch'))
      .mockResolvedValueOnce(rejection(409, 'INSUFFICIENT_STOCK'))
      .mockResolvedValueOnce(confirmation(5, 200));

    await submit('5');
    await screen.findByText(/Não foi possível saber/);
    await submit('99');
    await screen.findByText(/recusada/);
    await submit('5');
    await screen.findByText(/já estava confirmada/);

    const [uncertain, other, resent] = sentKeys();
    expect(other).not.toBe(uncertain);
    expect(resent).toBe(uncertain);
  });

  it('repete a chave do envio incerto depois de recarregar a página', async () => {
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch')).mockResolvedValueOnce(confirmation(5, 200));

    await submit('5');
    await screen.findByRole('alert');
    cleanup();
    render(<ReservationScreen />);
    await submit('5');
    await screen.findByText(/já estava confirmada/);

    const [uncertain, resent] = sentKeys();
    expect(resent).toBe(uncertain);
  });

  it('mantém a chave do envio incerto quando outra quantidade é confirmada', async () => {
    fetchMock
      .mockRejectedValueOnce(new TypeError('Failed to fetch'))
      .mockResolvedValueOnce(confirmation(2))
      .mockResolvedValueOnce(confirmation(5, 200));

    await submit('5');
    await screen.findByRole('alert');
    await submit('2');
    await screen.findByText(/Reserva confirmada: 2/);
    await submit('5');
    await screen.findByText(/já estava confirmada: 5/);

    const [uncertain, , resent] = sentKeys();
    expect(resent).toBe(uncertain);
  });

  it('repete a chave quando a página é recarregada durante o envio', async () => {
    fetchMock.mockReturnValueOnce(new Promise(() => {})).mockResolvedValueOnce(confirmation(5, 200));

    await submit('5');
    cleanup();
    render(<ReservationScreen />);
    await submit('5');
    await screen.findByText(/já estava confirmada/);

    const [interrupted, resent] = sentKeys();
    expect(resent).toBe(interrupted);
  });

  it('com o armazenamento da aba bloqueado, envia e repete a chave sem travar', async () => {
    const blocked = () => {
      throw new DOMException('blocked', 'SecurityError');
    };
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(blocked);
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(blocked);
    vi.spyOn(Storage.prototype, 'removeItem').mockImplementation(blocked);
    vi.spyOn(console, 'warn').mockImplementation(() => {});
    fetchMock
      .mockRejectedValueOnce(new TypeError('Failed to fetch'))
      .mockResolvedValueOnce(confirmation(5, 200))
      .mockResolvedValueOnce(confirmation(5));

    await submit('5');
    await screen.findByRole('alert');
    await submit('5');
    await screen.findByText(/já estava confirmada/);
    await submit('5');
    await screen.findByText(/Reserva confirmada/);

    const [uncertain, resent, next] = sentKeys();
    expect(resent).toBe(uncertain);
    expect(next).not.toBe(uncertain);
  });

  it('registra o status HTTP quando a resposta não é JSON', async () => {
    fetchMock.mockResolvedValue(new Response('', { status: 500 }));

    await submit('3');
    await screen.findByRole('alert');

    expect(vi.mocked(console.error).mock.calls.flat().map(String).join()).toContain('HTTP 500');
  });

  it('desiste da espera em dez segundos', async () => {
    const deadline = new AbortController();
    const timeout = vi.spyOn(AbortSignal, 'timeout').mockReturnValue(deadline.signal);
    fetchMock.mockImplementation(
      (_url, init) =>
        new Promise((_resolve, reject) => {
          init?.signal?.addEventListener('abort', () => reject(new DOMException('timed out', 'TimeoutError')));
        }),
    );

    await submit('3');
    expect(timeout).toHaveBeenCalledWith(10_000);
    deadline.abort();

    expect(await screen.findByRole('alert')).toHaveTextContent(/Não foi possível saber/);
  });

  it('usa outra chave quando a quantidade muda', async () => {
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch')).mockResolvedValueOnce(confirmation(2));

    await submit('3');
    await screen.findByRole('alert');
    await submit('2');
    await screen.findByText(/Reserva confirmada/);

    expect(new Set(sentKeys()).size).toBe(2);
  });

  it('usa outra chave depois de uma resposta definitiva', async () => {
    fetchMock
      .mockResolvedValueOnce(confirmation(3))
      .mockResolvedValueOnce(rejection(409, 'INSUFFICIENT_STOCK'))
      .mockResolvedValueOnce(confirmation(3));

    await submit('3');
    await screen.findByText(/Reserva confirmada/);
    await submit('3');
    await screen.findByRole('alert');
    await submit('3');
    await screen.findByText(/Reserva confirmada/);

    expect(new Set(sentKeys()).size).toBe(3);
  });
});

describe('tela-reserva/TC-05 — CA-05: envio em andamento', () => {
  it('avisa que está enviando e ignora novos envios até a resposta', async () => {
    let answer: (response: Response) => void = () => {};
    fetchMock.mockReturnValue(
      new Promise((resolve) => {
        answer = resolve;
      }),
    );
    const user = userEvent.setup();

    await user.type(quantityField(), '3{Enter}');

    expect(screen.getByRole('status')).toHaveTextContent('Enviando a reserva...');
    expect(screen.getByRole('button', { name: 'Reservar' })).toHaveAttribute('aria-disabled', 'true');
    expect(quantityField().closest('form')).toHaveAttribute('aria-busy', 'true');
    expect(quantityField()).toHaveAttribute('readonly');

    await user.type(quantityField(), '{Enter}');
    await user.click(screen.getByRole('button', { name: 'Reservar' }));
    expect(fetchMock).toHaveBeenCalledOnce();

    answer(confirmation(3));
    expect(await screen.findByText(/Reserva confirmada/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Reservar' })).toHaveAttribute('aria-disabled', 'false');
  });
});
